import os
import hashlib
import imghdr
import magic
import requests
import mimetypes
from urllib.parse import urlparse
from pathlib import Path
from typing import Tuple, Optional

class UbuntuImageFetcher:
    def __init__(self):
        self.download_dir = Path("Fetched_Images")
        self.downloaded_hashes = set()
        self._setup_directories()
        self._load_downloaded_hashes()

    def _setup_directories(self):
        """Create necessary directories and ensure they exist."""
        self.download_dir.mkdir(exist_ok=True, parents=True)
        
    def _load_downloaded_hashes(self):
        """Load hashes of previously downloaded images to prevent duplicates."""
        try:
            for img_file in self.download_dir.glob('*'):
                if img_file.is_file():
                    self.downloaded_hashes.add(self._calculate_file_hash(img_file))
        except Exception as e:
            print(f"⚠ Warning: Could not load existing image hashes: {e}")

    def _calculate_file_hash(self, filepath):
        """Calculate MD5 hash of a file to detect duplicates."""
        hash_md5 = hashlib.md5()
        with open(filepath, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_md5.update(chunk)
        return hash_md5.hexdigest()

    def _get_content_type(self, response):
        """Get content type from response headers."""
        content_type = response.headers.get('content-type', '').lower()
        return content_type.split(';')[0]  # Remove charset if present

    def _is_image_type(self, content_type: str) -> bool:
        """Check if the content type is a valid image type."""
        valid_image_types = {
            'image/jpeg', 'image/png', 'image/gif',
            'image/bmp', 'image/webp', 'image/tiff',
            'image/svg+xml', 'image/x-icon'
        }
        return content_type.lower() in valid_image_types
    
    def _validate_image_file(self, filepath: Path) -> Tuple[bool, str]:
        """
        Validate that the downloaded file is actually an image and safe.
        
        Args:
            filepath: Path to the downloaded file
            
        Returns:
            Tuple of (is_valid, message)
        """
        try:
            # Check file size (max 50MB)
            max_size = 50 * 1024 * 1024  # 50MB
            file_size = filepath.stat().st_size
            if file_size > max_size:
                return False, f"File too large ({file_size/1024/1024:.2f}MB > 50MB)"
                
            # Check file type using magic numbers
            mime = magic.Magic(mime=True)
            detected_type = mime.from_file(str(filepath))
            
            if not self._is_image_type(detected_type):
                return False, f"Invalid image type: {detected_type}"
                
            # Additional validation using imghdr
            image_type = imghdr.what(filepath)
            if not image_type:
                return False, "File is not a valid image"
                
            # Check for common image file extensions
            valid_extensions = {'jpeg', 'jpg', 'png', 'gif', 'bmp', 'webp', 'tiff', 'svg', 'ico'}
            if image_type.lower() not in valid_extensions:
                return False, f"Unsupported image format: {image_type}"
                
            # Basic check for embedded scripts in SVG files
            if image_type.lower() == 'svg':
                with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read().lower()
                    if '<script' in content or 'javascript:' in content:
                        return False, "SVG contains potentially malicious scripts"
            
            return True, ""
            
        except Exception as e:
            return False, f"Security validation failed: {str(e)}"

    def _generate_filename(self, url, content_type):
        """Generate a filename from URL or use a default name with proper extension."""
        parsed = urlparse(url)
        filename = os.path.basename(parsed.path)
        
        if not filename or '.' not in filename:
            # If no extension in URL, use content type
            ext = mimetypes.guess_extension(content_type) or '.bin'
            filename = f"downloaded_image{ext}"
        
        # Sanitize filename
        filename = "".join(c for c in filename if c.isalnum() or c in '._- ')
        return filename

    def download_image(self, url):
        """Download an image from a URL with safety checks."""
        try:
            # Initial HEAD request to check headers
            response = requests.head(url, timeout=10, allow_redirects=True)
            response.raise_for_status()
            
            # Check content type
            content_type = self._get_content_type(response)
            if not self._is_image_type(content_type):
                return f"✗ URL does not point to an image (Content-Type: {content_type})"
            
            # Check content length if available
            content_length = int(response.headers.get('content-length', 0))
            if content_length > 50 * 1024 * 1024:  # 50MB limit
                return "✗ File too large (maximum 50MB)"
            
            # Get the final URL after redirects
            final_url = response.url
            
            # Download the actual content
            response = requests.get(final_url, stream=True, timeout=30)
            response.raise_for_status()
            
            # Generate filename and check for duplicates
            filename = self._generate_filename(final_url, content_type)
            filepath = self.download_dir / filename
            
            # Handle duplicate filenames
            counter = 1
            while filepath.exists():
                name, ext = os.path.splitext(filename)
                filename = f"{name}_{counter}{ext}"
                filepath = self.download_dir / filename
                counter += 1
            
            # Save the image to a temporary file first
            temp_file = filepath.with_suffix('.tmp')
            try:
                with open(temp_file, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        if chunk:  # filter out keep-alive chunks
                            f.write(chunk)
                
                self.downloaded_hashes.add(file_hash)
                return f"✓ Successfully fetched: {filename}\n  Saved to: {filepath}"
                
            except Exception as e:
                os.remove(filepath)  # Clean up if verification fails
                return f"✗ Downloaded file is corrupted or not an image: {e}"

        except requests.exceptions.RequestException as e:
            return f"✗ Connection error: {e}"
        except Exception as e:
            return f"✗ An error occurred: {e}"

VERSION = "1.0.0"

def main():
    """
    Main function to run the Ubuntu Image Fetcher.
    Handles user input, downloads images, and manages the application flow.
    """
    print("=" * 60)
    print("Welcome to the Ubuntu Image Fetcher".center(60))
    print(f"Version {VERSION}".center(60))
    print("A tool for mindfully collecting images from the web".center(60))
    print("=" * 60)
    print("\nEnter one or more image URLs, one per line.")
    print("Press Enter twice when finished or type 'exit' to quit.\n")
    
    fetcher = UbuntuImageFetcher()
    
    while True:
        urls = []
        print("Enter URLs (press Enter twice to start downloading):")
        
        # Collect multiple URLs
        while True:
            try:
                url = input("> ").strip()
                if url.lower() == 'exit':
                    print("\nThank you for using Ubuntu Image Fetcher. Goodbye!")
                    return
                
                if not url:
                    if urls:  # Empty line after URLs means start downloading
                        break
                    continue
                    
                if not url.startswith(('http://', 'https://')):
                    print("⚠ Please include http:// or https:// in the URL")
                    continue
                    
                urls.append(url)
                
            except (KeyboardInterrupt, EOFError):
                print("\n\nThank you for using Ubuntu Image Fetcher. Goodbye!")
                return
        
        # Process all collected URLs
        if not urls:
            continue
            
        print(f"\n{' Processing URLs ':=^60}")
        for url in urls:
            print(f"\nFetching: {url}")
            result = fetcher.download_image(url)
            print(result)
        
        print("\n" + "=" * 60)
        print("Connection strengthened. Community enriched.".center(60))
        print("=" * 60 + "\n")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\nA critical error occurred: {e}")
        print("Please report this issue to help improve the tool.")
        raise
