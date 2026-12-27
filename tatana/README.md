<div align="center">

# Taťána

**Nataša's cub who reads and writes: reads aloud what the cameras see, types what you say.**

↑ [Nataša](../natasa/README.md) · [NIC-Crazy_Ivan](../README.md)

</div>

---

Taťána is one of [Nataša](../natasa/README.md)'s cubs: she reads on the headband herself, and with
the suit she also types into a computer.

> **Do you have text read aloud to you?** What bothers you most about today's readers?
> → [answer on GitHub](https://github.com/Project-NIC/NIC-Crazy_Ivan/issues/new?title=Ta%C5%A5%C3%A1na%3A%20Do%20you%20have%20text%20read%20aloud%20to%20you%3F&body=Do%20you%20have%20text%20read%20aloud%20to%20you%3F%20What%20bothers%20you%20most%20about%20today%27s%20readers%3F%0A%0AAnswer%3A%20) · [by e-mail](mailto:n.i.c.laboratories@gmail.com?subject=Ta%C5%A5%C3%A1na%3A%20Do%20you%20have%20text%20read%20aloud%20to%20you%3F&body=Do%20you%20have%20text%20read%20aloud%20to%20you%3F%20What%20bothers%20you%20most%20about%20today%27s%20readers%3F%0A%0AAnswer%3A%20)

## On the headband: the small family

- **Books:** text to speech runs on Nataša with no internet: Piper, a neural speech synthesizer
  that runs in real time even on a Raspberry Pi 4, has a Czech voice (Jirka). A book in plain
  text takes hundreds of kilobytes, a few megabytes at most, so a library of thousands fits on her
  eMMC. You choose a book by voice, and Taťána carries on where it stopped; the buttons take the
  next or the previous sentence, paragraph or chapter (see
  [Nataša's software](../natasa/SOFTWARE.md#buttons-and-vibration)).
- **A text the cameras see:** "read", and she reads aloud a letter, a menu, a sign, the cameras at
  full resolution while the wearer stands, an OCR model on Nataša's NPU; which model, and how it
  takes Czech with its diacritics, is chosen when measured.
- **Dictation on her own** is the phone's: Nataša is its headset, and the phone's own dictation
  takes her microphones.
- **The phone's screen** is read by the phone's own screen reader, through her.

## With the suit: the big family

- **Dictation on Baťa:** you click where the text should go; once the cursor blinks, you speak.
  Speech recognition runs on Baťa's processor: NVIDIA's **Parakeet TDT 0.6B v3** through
  sherpa-onnx, quantized to int8. It takes 25 European languages, Czech among them, with a word
  error rate of 11.01% on FLEURS' Czech, under the CC-BY-4.0 licence (its model card, August
  2025). It needs no NPU and no Hailo. The text is written once a sentence is said, so it need
  not keep up word by word. whisper.cpp, a version of OpenAI's Whisper, stays the fallback.
- The text goes out in the suit's HID mode (see [Baťa](../bata/SOFTWARE.md#output-modes)): into
  Borovičok over the cable, or into any other computer as a USB keyboard, wherever the cursor is,
  in a word processor or anywhere else. Nothing is installed on the other computer.
- **The keyboard layout:** a USB keyboard sends the codes of keys, not letters; the other
  computer turns them into letters by its own layout. Czech letters (ě, š, č, ř, ž, ů…) come out
  right only when it has the Czech layout set, and Taťána types for that layout.
- **The computer's screen:** a keyboard can only write, so the HID mode cannot read the screen.
  That needs the computer's side: its own screen reader, or, with the whole suit, the glasses and
  a second computer, the two systems linked, so the suit both controls the computer and reads
  from it.

## Open questions

- Piper's Czech voice on Nataša's Cortex-A53 in real time, and the OCR model on her NPU with Czech,
  measured: the tightest of her tasks, Piper's medium voices taking a real-time factor of ~0.8 on
  one thread of a Raspberry Pi 4's A72 and ~0.35 on four (sherpa-onnx's page of models), the A53
  slower,
- Parakeet on Baťa's two A76 cores beside Pomoščnik, how well it takes spoken Czech in practice:
  the v2 model in int8 takes a real-time factor of 0.22 on one A76 of an RK3588 and 0.088 on four
  (sherpa-onnx's NeMo transducer page), v3 of the same size not measured there,
- voice commands for the library,
- the link to a second computer for reading its screen.
