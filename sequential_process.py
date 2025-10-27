import os
import time
from PIL import Image, ImageDraw, ImageFont

def sequential_processing(input_folder, output_folder, watermark_text="Watermark"):
    
    start_time = time.time()

    # Create output directory if it doesn't exist
    os.makedirs(output_folder, exist_ok=True)

    for class_folder in os.listdir(input_folder):
        class_input_path = os.path.join(input_folder, class_folder)
        class_output_path = os.path.join(output_folder, class_folder)

        if os.path.isdir(class_input_path):
            os.makedirs(class_output_path, exist_ok=True)

            for image_name in os.listdir(class_input_path):
                image_input_path = os.path.join(class_input_path, image_name)
                image_output_path = os.path.join(class_output_path, image_name)

                try:
                    with Image.open(image_input_path) as img:
                        # Resize image
                        img = img.resize((128, 128))

                        # Add watermark
                        draw = ImageDraw.Draw(img)
                        
                        # Try to load a font, if not, use default
                        try:
                            font = ImageFont.truetype("arial.ttf", 15)
                        except IOError:
                            font = ImageFont.load_default()

                        bbox = draw.textbbox((0, 0), watermark_text, font=font)
                        text_width = bbox[2] - bbox[0]
                        text_height = bbox[3] - bbox[1]
                        
                        # Position watermark at bottom right
                        x = img.width - text_width - 10
                        y = img.height - text_height - 10
                        
                        draw.text((x, y), watermark_text, font=font, fill=(0, 0, 0, 128)) # Black, semi-transparent

                        # Save processed image
                        img.save(image_output_path)
                except Exception as e:
                    print(f"Error processing {image_input_path}: {e}")

    end_time = time.time()
    print(f"Sequential Processing Time: {end_time - start_time:.2f} seconds")

if __name__ == "__main__":
    input_dataset_folder = "Image_dataset"
    output_dataset_folder = "output_seq"
    sequential_processing(input_dataset_folder, output_dataset_folder)
