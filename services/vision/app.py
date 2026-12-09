import gradio as gr

from pose_processor import process_video


with gr.Blocks() as demo:
    gr.Markdown(
        "# Strength Platform - Pose Preview\n"
        "Upload a short video with one person. "
        "The result shows body landmarks, not a technique assessment."
    )

    source = gr.Video(
        label="Input video",
        sources=["upload"],
        height=420,
    )

    analyze = gr.Button("Detect body landmarks", variant="primary")

    status = gr.Textbox(label="Processing result", interactive=False)
    result_video = gr.Video(
        label="Video with landmarks",
        height=420,
    )
    gr.Markdown(
        "Landmark visibility: green ≥ 0.8; yellow ≥ 0.5; "
        "gray < 0.5. Colors do not indicate correct technique."
    )
    result_json = gr.File(label="Download landmark data")

    analyze.click(
        fn=process_video,
        inputs=[source],
        outputs=[result_video, result_json, status],
        concurrency_limit=1,
    )


if __name__ == "__main__":
    demo.queue().launch(
        server_name="127.0.0.1",
        share=False,
        inbrowser=True,
    )