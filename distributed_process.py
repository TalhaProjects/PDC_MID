import os
import time
import multiprocessing
from PIL import Image, ImageDraw, ImageFont

def get_all_image_paths(input_folder, output_folder):
    """Walks through the input folder and prepares a list of (input, output) path tuples."""
    image_paths = []
    for class_folder in os.listdir(input_folder):
        class_input_path = os.path.join(input_folder, class_folder)
        class_output_path = os.path.join(output_folder, class_folder)

        if os.path.isdir(class_input_path):
            os.makedirs(class_output_path, exist_ok=True)
            for image_name in os.listdir(class_input_path):
                image_input_path = os.path.join(class_input_path, image_name)
                image_output_path = os.path.join(class_output_path, image_name)
                image_paths.append((image_input_path, image_output_path))
    return image_paths

def process_image(image_path_tuple, watermark_text="Watermark"):
    """Processes a single image: resizes and adds a watermark."""
    image_input_path, image_output_path = image_path_tuple
    try:
        with Image.open(image_input_path) as img:
            # Ensure image is in a format that supports transparency for the watermark
            if img.mode != 'RGBA':
                img = img.convert('RGBA')

            # Resize image
            img = img.resize((128, 128))

            # Add watermark
            draw = ImageDraw.Draw(img)
            
            try:
                font = ImageFont.truetype("arial.ttf", 15)
            except IOError:
                font = ImageFont.load_default()

            bbox = draw.textbbox((0, 0), watermark_text, font=font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]
            
            x = img.width - text_width - 10
            y = img.height - text_height - 10
            
            # Create a transparent layer for the text
            text_layer = Image.new('RGBA', img.size, (255, 255, 255, 0))
            text_draw = ImageDraw.Draw(text_layer)
            text_draw.text((x, y), watermark_text, font=font, fill=(0, 0, 0, 128))

            # Composite the text layer onto the image
            img = Image.alpha_composite(img, text_layer)
            img = img.convert('RGB') # Convert back to RGB for saving as JPEG

            # Save processed image
            img.save(image_output_path)
    except Exception as e:
        print(f"Error processing {image_input_path}: {e}")

def node_task(node_id, image_paths, results_dict):
    """The task for each simulated node (process)."""
    print(f"Node {node_id} starting to process {len(image_paths)} images.")
    start_time = time.perf_counter()
    
    for path_tuple in image_paths:
        process_image(path_tuple)
        
    end_time = time.perf_counter()
    elapsed_time = end_time - start_time
    
    results_dict[node_id] = {
        'image_count': len(image_paths),
        'time': elapsed_time
    }
    print(f"Node {node_id} finished in {elapsed_time:.2f}s")

def run_sequential(all_paths):
    """Runs the processing sequentially to get a baseline time."""
    print("\n--- Running Sequential Processing (for comparison) ---")
    start_time = time.perf_counter()
    for path_tuple in all_paths:
        process_image(path_tuple)
    end_time = time.perf_counter()
    sequential_time = end_time - start_time
    print(f"Sequential processing took {sequential_time:.2f}s")
    return sequential_time

if __name__ == "__main__":
    input_folder = "Image_dataset"
    output_folder_seq = "output_seq"
    output_folder_dist = "output_parallel"
    NUM_NODES = 2

    # 1. Get all image paths and prepare output directories
    all_image_paths_seq = get_all_image_paths(input_folder, output_folder_seq)
    all_image_paths_dist = get_all_image_paths(input_folder, output_folder_dist)

    # 2. Run sequentially to get a baseline
    sequential_time = run_sequential(all_image_paths_seq)
    
    print(f"\n--- Running Distributed Processing with {NUM_NODES} Nodes ---")

    # 3. Divide tasks for distributed processing
    total_images = len(all_image_paths_dist)
    images_per_node = total_images // NUM_NODES
    image_chunks = []
    for i in range(NUM_NODES):
        start_index = i * images_per_node
        # The last node takes all remaining images
        end_index = (i + 1) * images_per_node if i < NUM_NODES - 1 else total_images
        image_chunks.append(all_image_paths_dist[start_index:end_index])

    # 4. Setup and run multiprocessing
    manager = multiprocessing.Manager()
    results_dict = manager.dict()
    processes = []
    
    dist_start_time = time.perf_counter()

    for i in range(NUM_NODES):
        node_id = i + 1
        process = multiprocessing.Process(target=node_task, args=(node_id, image_chunks[i], results_dict))
        processes.append(process)
        process.start()

    for p in processes:
        p.join()

    dist_end_time = time.perf_counter()
    total_dist_time = dist_end_time - dist_start_time

    # 5. Aggregate results and print summary
    print("\n--- Summary ---")
    for node_id, result in sorted(results_dict.items()):
        print(f"Node {node_id} processed {result['image_count']} images in {result['time']:.2f}s")

    print(f"Total distributed time: {total_dist_time:.2f}s")
    
    if sequential_time > 0:
        efficiency = sequential_time / total_dist_time
        print(f"Efficiency: {efficiency:.2f}x over sequential")
