import requests
from PIL import Image
from io import BytesIO
import pytesseract
from langchain_core.documents import Document

def extract_image_text(file_url):
    response = requests.get(file_url)
    image = Image.open(BytesIO(response.content))

    text = pytesseract.image_to_string(image)

    return [Document(page_content=text)]