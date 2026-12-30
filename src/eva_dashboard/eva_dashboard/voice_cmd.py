"""Commande vocale hors ligne avec Vosk (ROLE P5).

Ecoute le micro, reconnait du francais, et publie :
  - le texte reconnu sur /hmi/voice_text (retour visuel dans le dashboard)
  - une DEMANDE de mode sur /hmi/mode_request
    "activer mode autonome"    -> AUTONOMOUS
    "desactiver mode autonome" -> MANUAL

Pour passer en autonome :
    1. dire "vehicule activer mode autonome" (phrase d'activation "vehicule")
    2. dire "confirmer" (ou "annuler")
Le retour en manuel est immediat : "desactiver mode autonome".

La voix ne change jamais le mode directement : c'est vehicle_sim qui decide.

Prerequis (voir README) : pip install vosk sounddevice, et le modele
vosk-model-small-fr-0.22 dans le dossier indique par le parametre model_path.

Fiabilisation : grammaire restreinte (Vosk n'ecoute que les mots de GRAMMAR,
le reste devient [unk]).
"""
import json
import os
import queue
import threading
import time
import unicodedata

import rclpy
from rclpy.node import Node
from std_msgs.msg import String


WAKE_WORD = "vehicule"
WAKE_DELAY = 5.0       # secondes pour donner la commande apres "vehicule"
CONFIRM_DELAY = 15.0   # secondes pour dire "confirmer"

# Les seules expressions que Vosk peut reconnaitre (avec les accents).
GRAMMAR = [
    "véhicule",
    "véhicule activer mode autonome",
    "véhicule activer le mode autonome",
    "activer le mode autonome",
    "activez mode autonome",
    "désactiver mode autonome",
    "désactiver le mode autonome",
    "confirmer",
    "pas confirmer",
    "ne pas confirmer",
    "ne confirme pas",
    "je ne confirme pas",
    "activer mode autonome",
    "activez le mode autonome",
    "annuler",
    "pas",
    "[unk]",
]


def normalize(text):
    """Minuscules, sans accents."""
    text = unicodedata.normalize("NFD", text.lower())
    return "".join(c for c in text if unicodedata.category(c) != "Mn")


def parse_command(text):
    """Retourne le mode demande ("AUTONOMOUS" / "MANUAL") ou None."""
    t = normalize(text)
    if "autonome" not in t or "pas" in t.split():
        return None
    if "desactiv" in t:          # a tester AVANT "activ" (desactiver contient activ)
        return "MANUAL"
    if "activ" in t:
        return "AUTONOMOUS"
    return None


class VoiceSession:
    """Phrase d'activation et confirmation (sans ROS, donc testable)."""

    def __init__(self):
        self.awake_until = 0.0
        self.confirm_until = 0.0

    def feed(self, text, now):
        """Retourne (mode a demander ou None, message a afficher)."""
        words = normalize(text).split()
        mode = parse_command(text)

        if mode == "MANUAL":      # retour au manuel : toujours immediat
            self.awake_until = self.confirm_until = 0.0
            return "MANUAL", "Retour en manuel"

        if now < self.confirm_until:
            if "annuler" in words:
                self.confirm_until = 0.0
                return None, "Commande annulee"
            if words == ["confirmer"]:
                self.confirm_until = 0.0
                return "AUTONOMOUS", "Confirme : mode autonome demande"

            self.confirm_until = 0.0
            self.awake_until = 0.0
            return None, "Confirmation ambigue : commande annulee"

        if "[unk]" in words or "pas" in words:
            self.awake_until = self.confirm_until = 0.0
            return None, "Commande ignoree"

        awake = WAKE_WORD in words or now < self.awake_until
        if mode == "AUTONOMOUS":
            if not awake:
                return None, "Dites d'abord : vehicule"
            self.awake_until = 0.0
            self.confirm_until = now + CONFIRM_DELAY
            return None, "Mode autonome ? Dites : confirmer"

        if WAKE_WORD in words:
            self.awake_until = now + WAKE_DELAY
            return None, "J'ecoute..."
        return None, "Ignore"


class VoiceCmd(Node):
    def __init__(self):
        super().__init__("voice_cmd")
        self.declare_parameter("model_path", os.path.expanduser("~/vosk-model-small-fr-0.22"))
        self.declare_parameter("samplerate", 16000)
        self.declare_parameter("device", -1)   # -1 = micro par defaut

        self.pub_request = self.create_publisher(String, "/hmi/mode_request", 10)
        self.pub_text = self.create_publisher(String, "/hmi/voice_text", 10)

        self.session = VoiceSession()

        self._thread = threading.Thread(target=self._listen, daemon=True)
        self._thread.start()

    def _handle(self, text):
        mode, message = self.session.feed(text, time.monotonic())
        self.pub_text.publish(String(data=f"{text} - {message}"))
        if mode:
            self.pub_request.publish(String(data=mode))
        self.get_logger().info(f"Voix : {text!r} -> {message}")

    def _listen(self):
        try:
            import sounddevice as sd
            from vosk import KaldiRecognizer, Model
        except ImportError as exc:
            self.get_logger().error(f"Module manquant ({exc}). pip install vosk sounddevice")
            return

        model_path = self.get_parameter("model_path").value
        if not os.path.isdir(model_path):
            self.get_logger().error(f"Modele Vosk introuvable : {model_path}")
            return

        rate = int(self.get_parameter("samplerate").value)
        device = int(self.get_parameter("device").value)
        recognizer = KaldiRecognizer(Model(model_path), rate,
                                     json.dumps(GRAMMAR, ensure_ascii=False))
        audio = queue.Queue()

        def callback(indata, _frames, _time, _status):
            audio.put(bytes(indata))

        self.get_logger().info("Ecoute du micro...")
        with sd.RawInputStream(samplerate=rate, blocksize=4000, dtype="int16",
                               channels=1, callback=callback,
                               device=None if device < 0 else device):
            while rclpy.ok():
                try:
                    data = audio.get(timeout=0.2)
                except queue.Empty:
                    continue
                if recognizer.AcceptWaveform(data):
                    text = json.loads(recognizer.Result()).get("text", "")
                    if text:
                        self._handle(text)


def main(args=None):
    rclpy.init(args=args)
    node = VoiceCmd()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == "__main__":
    main()
