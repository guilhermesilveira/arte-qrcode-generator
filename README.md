# arte-qrcode-generator

An experimental QR code generator that tries to blend a QR code into a target image using Python with PIL, OpenCV, and `qrcode`.

The script generates a QR code for a given URI, divides a square target image (`input.jpg`) into blocks, and adjusts brightness per block to align with QR code modules.

## Usage

```bash
bash setup.sh
source venv/bin/activate
# Place a square image named input.jpg in the project root
python main.py
```

The experiment did not fully succeed in every run, but it remains a reference implementation for image-based QR styling.

## License

MIT — see [LICENSE](LICENSE).
