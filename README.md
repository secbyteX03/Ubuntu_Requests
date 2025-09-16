# Ubuntu Image Fetcher

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.6+](https://img.shields.io/badge/python-3.6+-blue.svg)](https://www.python.org/downloads/)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

A Python utility for mindfully downloading and organizing images from the web, built with Ubuntu principles in mind.

## 🌟 Features

- **Multiple URL Support**: Download multiple images in one go
- **Duplicate Detection**: Avoids downloading the same image twice using MD5 hashing
- **Security First**:
  - Validates file types using magic numbers
  - Scans for malicious content in SVG files
  - Enforces size limits (50MB max)
  - Uses temporary files during validation
- **Wide Format Support**: JPEG, PNG, GIF, BMP, WebP, TIFF, SVG, ICO
- **Organized Storage**: Automatically saves images to a dedicated directory
- **User-Friendly**: Clear command-line interface with helpful feedback
- **Error Handling**: Gracefully handles network issues and invalid URLs

## 📋 Requirements

- Python 3.6 or higher
- `requests` library

## 🚀 Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/secbyteX03/Ubuntu_Requests.git
   cd Ubuntu_Requests
   ```

2. Install the required packages:
   ```bash
   # Install core dependencies
   pip install -r requirements.txt
   
   # On Windows, you might need to install the magic binary:
   # pip install python-magic-bin
   
   # On Linux/macOS, you might need:
   # sudo apt-get install libmagic1  # Debian/Ubuntu
   # brew install libmagic           # macOS with Homebrew
   ```

## 🛠 Usage

Run the script:
```bash
python ubuntu_image_fetcher.py
```

### How to Use:
1. Enter one or more image URLs (one per line)
2. Press Enter twice to start downloading
3. Type 'exit' to quit the program

Example:
```
Enter URLs (press Enter twice to start downloading):
→ https://www.iana.org/_img/2025.01/iana-logo-header.svg
→ https://www.python.org/static/community_logos/python-logo-master-v3-TM.png

[Press Enter twice to start downloading]
```

## 🛡 Safety Features

- Verifies content type before downloading
- Implements a 50MB file size limit
- Sanitizes filenames to prevent path traversal
- Handles redirects properly
- Validates downloaded files are actually images

## 🗂 Project Structure

```
Ubuntu_Requests/
├── Fetched_Images/     # Directory for downloaded images
├── ubuntu_image_fetcher.py  # Main script
└── README.md           # This file
```

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Ubuntu Philosophy

"A person is a person through other persons." - Ubuntu philosophy

This tool is built with the spirit of Ubuntu, fostering community and connection through the responsible sharing of digital content.
