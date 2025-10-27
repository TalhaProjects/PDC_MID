import os
import time
from PIL import Image, ImageDraw, ImageFont
from concurrent.futures import ProcessPoolExecutor

def process_image(args):
    """Processes a single image: resizes and adds a watermark."""
    image_input_path, image_output_path, watermark_text = args
    try:
        with Image.open(image_input_path) as img:
            # Ensure image is in a format that supports transparency for the watermark
            if img.mode != 'RGBA':
                img = img.convert('RGBA')

            # Resize image
            img = img.resize((128, 128))

            # Add watermark
            draw = ImageDraw.Draw(img)
            
            # Try to load a font, if not, use default
            try:
                font = ImageFont.truetype("arial.ttf", 15)
            except IOError:
                font = ImageFont.load_default()

            # Create a transparent layer for the text
            text_layer = Image.new('RGBA', img.size, (255, 255, 255, 0))
            text_draw = ImageDraw.Draw(text_layer)

            bbox = text_draw.textbbox((0, 0), watermark_text, font=font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]
            
            # Position watermark at bottom right
            x = img.width - text_width - 10
            y = img.height - text_height - 10
            
            text_draw.text((x, y), watermark_text, font=font, fill=(0, 0, 0, 128)) # Black, semi-transparent

            # Composite the text layer onto the image
            img = Image.alpha_composite(img, text_layer)
            
            # Convert back to RGB for saving as JPEG
            img = img.convert('RGB')

            # Save processed image
            img.save(image_output_path)
    except Exception as e:
        print(f"Error processing {image_input_path}: {e}")

def run_processing(input_folder, output_folder, watermark_text, max_workers):
    """Runs the image processing in parallel and returns the execution time."""
    start_time = time.time()

    # Create a list of tasks (image paths and arguments)
    tasks = []
    for class_folder in os.listdir(input_folder):
        class_input_path = os.path.join(input_folder, class_folder)
        class_output_path = os.path.join(output_folder, class_folder)

        if os.path.isdir(class_input_path):
            os.makedirs(class_output_path, exist_ok=True)
            for image_name in os.listdir(class_input_path):
                image_input_path = os.path.join(class_input_path, image_name)
                image_output_path = os.path.join(class_output_path, image_name)
                tasks.append((image_input_path, image_output_path, watermark_text))

    # Use ProcessPoolExecutor to run tasks in parallel
    with ProcessPoolExecutor(max_workers=max_workers) as executor:
        executor.map(process_image, tasks)

    end_time = time.time()
    return end_time - start_time

def main():
    input_dataset_folder = "Image_dataset"
    output_dataset_folder = "output_parallel"
    watermark_text = "Watermark"
    
    # Worker configurations to test
    worker_counts = [1, 2, 4, 8]
    results = []

    print("Starting image processing...")

    for workers in worker_counts:
        # Create a unique output directory for each worker configuration to avoid conflicts
        output_folder_for_run = os.path.join(output_dataset_folder, f"{workers}_workers")
        os.makedirs(output_folder_for_run, exist_ok=True)
        
        print(f"Running with {workers} worker(s)...")
        elapsed_time = run_processing(input_dataset_folder, output_folder_for_run, watermark_text, workers)
        results.append({"workers": workers, "time": elapsed_time})
        print(f"Finished in {elapsed_time:.2f} seconds.")

    # Calculate speedup and display the table
    baseline_time = results[0]['time']
    
    print("\n" + "="*35)
    print("||      Parallel Processing      ||")
    print("="*35)
    print(f"{'Workers':<10} | {'Time (s)':<10} | {'Speedup':<10}")
    print("-" * 35)
    
    for result in results:
        workers = result['workers']
        time_taken = result['time']
        if time_taken > 0:
            speedup = baseline_time / time_taken
        else:
            speedup = float('inf') # Should not happen
        
        print(f"{workers:<10} | {time_taken:<10.2f} | {speedup:.2f}x")

if __name__ == "__main__":
    main()
