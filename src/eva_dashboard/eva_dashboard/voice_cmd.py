"""Commande vocale hors ligne avec Vosk (ROLE P5).

Ecoute le micro, reconnait du francais, et publie :
  - le texte reconnu sur /hmi/voice_text (retour visuel dans le dashboard)
  - une DEMANDE de mode sur /hmi/mode_request
    "activer mode autonome"    -> AUTONOMOUS
    "desactiver mode autonome" -> MANUAL

La voix ne change jamais le mode directement : c'est vehicle_sim qui decide.

Prerequis (voir README) : pip install vosk sounddevice, et le modele
vosk-model-small-fr-0.22 dans le dossier indique par le parametre model_path.

A faire (P5) : grammaire restreinte pour fiabiliser la reconnaissance,
phrase d'activation, confirmation, mesure du taux d'erreur.
"""
import json
import os
import queue
import threading
import unicodedata

import rclpy
from rclpy.node import Node
from std_msgs.msg import String


def normalize(text):
    """Minuscules, sans accents."""
    text = unicodedata.normalize("NFD", text.lower())
    return "".join(c for c in text if unicodedata.category(c) != "Mn")


def parse_command(text):
    """Retourne le mode demande ("AUTONOMOUS" / "MANUAL") ou None."""
    t = normalize(text)
    if "autonome" not in t:
        return None
    if "desactiv" in t:          # a tester AVANT "activ" (desactiver contient activ)
        return "MANUAL"
    if "activ" in t:
        return "AUTONOMOUS"
    return None


class VoiceCmd(Node):
    def __init__(self):
        super().__init__("voice_cmd")
        self.declare_parameter("model_path", os.path.expanduser("~/vosk-model-small-fr-0.22"))
        self.declare_parameter("samplerate", 16000)
        self.declare_parameter("device", -1)   # -1 = micro par defaut

        self.pub_request = self.create_publisher(String, "/hmi/mode_request", 10)
        self.pub_text = self.create_publisher(String, "/hmi/voice_text", 10)

        self._thread = threading.Thread(target=self._listen, daemon=True)
        self._thread.start()

    def _handle(self, text):
        self.pub_text.publish(String(data=text))
        mode = parse_command(text)
        if mode:
            self.pub_request.publish(String(data=mode))
            self.get_logger().info(f"Voix : {text!r} -> demande {mode}")
        else:
            self.get_logger().info(f"Voix : {text!r} (ignore)")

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
        recognizer = KaldiRecognizer(Model(model_path), rate)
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
