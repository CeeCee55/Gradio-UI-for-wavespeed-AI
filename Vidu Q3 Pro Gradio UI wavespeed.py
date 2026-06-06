import gradio as gr
import requests
import os

# Define the API endpoint and insert your API key here
API_URL = "https://api.wavespeed.ai/api/v3/vidu/q3/image-to-video-pro"  # Replace with the exact endpoint if different
API_KEY = "YOUR API KEY HERE"

def generate_video(
    image_path,
    prompt,
    resolution,
    duration,
    movement_amplitude,
    generate_audio,
    bgm,
    seed,
    enable_safety_checker
):
    if not image_path:
        return None, "Error: Please upload an image."
    if not prompt:
        return None, "Error: Please provide a prompt."

    # Prepare the form data payload
    payload = {
        "prompt": prompt,
        "resolution": resolution,
        "duration": duration,
        "movement_amplitude": movement_amplitude,
        "generate_audio": str(generate_audio).lower(),
        "enable_safety_checker": str(enable_safety_checker).lower()
    }

    # Optional parameters
    if bgm:
        payload["bgm"] = bgm
    if seed is not None and seed != 0:
        payload["seed"] = int(seed)

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        # Note: When passing 'files', requests will automatically set the Content-Type to multipart/form-data
    }

    try:
        # Open the directly uploaded picture
        with open(image_path, 'rb') as img_file:
            files = {
                'image': img_file
            }

            # Make the API request
            response = requests.post(API_URL, data=payload, files=files, headers=headers)
            response.raise_for_status()

            # Extract video URL from the response (Adjust keys based on actual API response JSON structure)
            result = response.json()

            # Typically, APIs return a URL to the generated video or a task ID
            video_url = result.get("video_url") or result.get("output_url") or result.get("url")

            if video_url:
                return video_url, "Success! Video generated."
            else:
                return None, f"Video generated, but could not parse URL from response: {result}"

    except requests.exceptions.RequestException as e:
        error_msg = f"API Request Error: {str(e)}"
        if hasattr(e, 'response') and e.response is not None:
            error_msg += f"\nDetails: {e.response.text}"
        return None, error_msg


# Build the Gradio Interface
with gr.Blocks(theme=gr.themes.Soft()) as demo:
    gr.Markdown("# Vidu Q3 Image-to-Video Pro")
    gr.Markdown("Generate high-resolution videos from images with exceptional visual fidelity.")

    with gr.Row():
        with gr.Column(scale=1):
            # Option to upload pictures directly
            image_input = gr.Image(
                type="filepath",
                label="Reference Image (Upload Picture)",
                height=300
            )
            prompt_input = gr.Textbox(
                label="Prompt",
                placeholder="Describe the desired motion, camera movement, and action in detail...",
                lines=4
            )

            with gr.Row():
                resolution_input = gr.Dropdown(
                    choices=["720p", "1080p", "2k", "4k"],
                    value="720p",
                    label="Resolution"
                )
                duration_input = gr.Slider(
                    minimum=1,
                    maximum=16,
                    step=1,
                    value=5,
                    label="Duration (seconds)"
                )

            movement_input = gr.Dropdown(
                choices=["auto", "small", "medium", "large"],
                value="auto",
                label="Movement Amplitude"
            )

            with gr.Row():
                audio_input = gr.Checkbox(value=True, label="Generate Synchronized Audio")
                safety_checker_input = gr.Checkbox(
                    value=False,
                    label="Enable Safety Checker"
                )

            bgm_input = gr.Textbox(label="Background Music (BGM)", placeholder="Optional BGM description or track...")
            seed_input = gr.Number(label="Seed (Optional)", value=0, precision=0)

            submit_btn = gr.Button("Generate Video", variant="primary")

        with gr.Column(scale=1):
            video_output = gr.Video(label="Generated Output")
            status_output = gr.Textbox(label="Status / Logs", interactive=False)

    submit_btn.click(
        fn=generate_video,
        inputs=[
            image_input, prompt_input, resolution_input, duration_input,
            movement_input, audio_input, bgm_input, seed_input, safety_checker_input
        ],
        outputs=[video_output, status_output]
    )

if __name__ == "__main__":
    demo.launch()