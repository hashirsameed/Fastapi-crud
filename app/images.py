from dotenv import load_dotenv
import os
from imagekitio import ImageKit

load_dotenv()

imagekit = ImageKit(
    private_key=os.getenv("IMAGEKIT_PRIVATE_KEY"),
    # Newer `imagekitio` uses `password` for Basic Auth.
    # In many setups this is your public key (or an app password) — keep it in `.env`.
    password=os.getenv("IMAGEKIT_PUBLIC_KEY"),
    # Keep base_url default unless you have a custom API endpoint.
)