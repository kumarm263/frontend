import collections.abc
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor

def create_presentation():
    prs = Presentation()

    # Define some colors
    GREEN_DARK = RGBColor(34, 139, 34)
    GREEN_LIGHT = RGBColor(144, 238, 144)
    BLACK = RGBColor(0, 0, 0)
    WHITE = RGBColor(255, 255, 255)

    def add_slide(title_text, content_text=None, layout_index=1):
        """Helper to add a slide with title and content."""
        slide_layout = prs.slide_layouts[layout_index]
        slide = prs.slides.add_slide(slide_layout)
        
        # Set title
        title = slide.shapes.title
        title.text = title_text
        
        # Style title
        for paragraph in title.text_frame.paragraphs:
            paragraph.font.color.rgb = GREEN_DARK
            paragraph.font.bold = True

        # Set content if provided
        if content_text:
            content = slide.placeholders[1]
            content.text = content_text

        return slide

    # 1. Title Slide
    slide_layout = prs.slide_layouts[0] # Title Slide layout
    slide = prs.slides.add_slide(slide_layout)
    title = slide.shapes.title
    subtitle = slide.placeholders[1]
    
    title.text = "EcoVision\nAI-Powered Smart Farming Assistant"
    subtitle.text = "Empowering Farmers with Technology\n\n[Your Name/Team Name]\nHackceler8"
    
    # Style Title Slide
    for paragraph in title.text_frame.paragraphs:
        paragraph.font.color.rgb = GREEN_DARK
        paragraph.font.bold = True
        paragraph.font.size = Pt(54)

    # 2. Problem Statement
    content = (
        "Challenges in Modern Agriculture:\n"
        "• Crop Diseases & Pests: Major cause of yield loss.\n"
        "• Unpredictable Weather: Climate change affecting planing.\n"
        "• Inefficient Fertilizer Use: Harmful to soil and expensive.\n"
        "• Knowledge Gap: Lack of expert guidance in remote areas.\n\n"
        "Need for a solution that is accessible, expert, and real-time."
    )
    add_slide("Problem Statement", content)

    # 3. Our Solution: EcoVision
    content = (
        "A holistic AI-powered web platform for farmers.\n\n"
        "• Real-time Disease Detection: Immediate diagnosis from photos.\n"
        "• Smart Recommendations: Pesticides, organic alternatives, and dosages.\n"
        "• Resource Optimization: Fertilizer advice based on crop and soil.\n"
        "• Accessibility: Multilingual support and voice instructions."
    )
    add_slide("Our Solution", content)

    # 4. Key Features
    slide = add_slide("Key Features")
    # Using a bullet point layout or just adding text
    # Let's customize the content text frame
    tf = slide.placeholders[1].text_frame
    tf.text = "1. AI Crop Disease Detection"
    p = tf.add_paragraph()
    p.text = "   - Uses Deep Learning (CNN) to identify diseases."
    p.level = 1
    
    p = tf.add_paragraph()
    p.text = "2. Fertilizer Recommendations"
    p = tf.add_paragraph()
    p.text = "   - Prevents overuse, saves cost, protects soil."
    p.level = 1

    p = tf.add_paragraph()
    p.text = "3. Multilingual Support"
    p = tf.add_paragraph()
    p.text = "   - Supports regional languages (Hindi, Tamil, Telugu, etc.)."
    p.level = 1

    p = tf.add_paragraph()
    p.text = "4. User-Friendly Interface"
    p = tf.add_paragraph()
    p.text = "   - Simple UI designed for non-tech-savvy users."
    p.level = 1

    # 5. Technical Architecture
    content = (
        "Frontend:\n"
        "• React.js + Vite (Fast, Responsive UI)\n"
        "• Tailwind CSS / Shadcn UI (Modern Design)\n\n"
        "Backend:\n"
        "• Python (Core Logic)\n"
        "• Streamlit (Rapid Application Development)\n"
        "• TensorFlow / Keras (AI Model Inference)\n"
        "• Pandas & NumPy (Data Processing)"
    )
    add_slide("Technical Architecture", content)

    # 6. Future Scope
    content = (
        "• Mobile Application for offline access.\n"
        "• IoT Integration for automated soil testing.\n"
        "• Drone Integration for large-scale field monitoring.\n"
        "• Marketplace for buying/selling organic produce."
    )
    add_slide("Future Scope", content)

    # 7. Thank You
    slide_layout = prs.slide_layouts[0]
    slide = prs.slides.add_slide(slide_layout)
    title = slide.shapes.title
    title.text = "Thank You!"
    
    subtitle = slide.placeholders[1]
    subtitle.text = "Questions?\n\nEcoVision Team"
    
    for paragraph in title.text_frame.paragraphs:
        paragraph.font.color.rgb = GREEN_DARK

    # Save
    output_path = "EcoVision_Presentation.pptx"
    prs.save(output_path)
    print(f"Presentation saved to {output_path}")

if __name__ == "__main__":
    try:
        create_presentation()
    except Exception as e:
        print(f"Error creating presentation: {e}")
