from PIL import Image
import requests
from io import BytesIO
#import io 
def scrape(currentView):
    x = currentView

    urls = ["https://s.w-x.co/staticmaps/wu/wu/satir1200_cur/usanw/animate.png",
        "https://s.w-x.co/staticmaps/wu/wu/satir1200_cur/usanc/animate.png",
        "https://s.w-x.co/staticmaps/wu/wu/satir1200_cur/usane/animate.png",
        "https://s.w-x.co/staticmaps/wu/wu/satir1200_cur/usawc/animate.png",
        "https://s.w-x.co/staticmaps/wu/wu/satir1200_cur/usace/animate.png",
        "https://s.w-x.co/staticmaps/wu/wu/satir1200_cur/usaec/animate.png",
        "https://s.w-x.co/staticmaps/wu/wu/satir1200_cur/usasw/animate.png",
        "https://s.w-x.co/staticmaps/wu/wu/satir1200_cur/usasc/animate.png",
        "https://s.w-x.co/staticmaps/wu/wu/satir1200_cur/usase/animate.png",
        ]

    locations = ["North West","North Central","North East",
                 "West Central","Central","East Central",
                 "South West","South Central","South East",]
    
    url = urls[x]  # Replace with your GIF URL

    try:
        # Download the GIF from the URL
        response = requests.get(url, timeout=30)
        response.raise_for_status()

        # Open the GIF image from the response
        img = Image.open(BytesIO(response.content))

        # Get the number of frames in the GIF
        num_frames = img.n_frames

        # Set the frame to the last one
        img.seek(num_frames - 1)

        # Get the dimensions of the image
        width, height = img.size

        # Crop the bottom 50 pixels off the image
        cropped_img = img.crop((0, 0, width, height - 100))

        # Save the cropped last frame as a PNG image
        cropped_img.save("frame.png")
        print(f"Last frame cropped and saved as frame.png")
        return True

    except requests.exceptions.RequestException as e:
        print(f"Error downloading the GIF: {e}")
    except Exception as e:
        print(f"Error processing the GIF: {e}")
    return False


#def drawStats()


 
