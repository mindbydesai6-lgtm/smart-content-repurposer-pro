import streamlit as st
import google.generativeai as genai
from youtube_transcript_api import YouTubeTranscriptApi
import re

# Page Configuration - Modern & Professional Premium Look
st.set_page_config(
    page_title="Smart AI Content Repurposer Pro",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Premium SaaS UI Look
st.markdown("""
    <style>
    .main { background-color: #f8f9fa; }
    .stButton>button {
        background-color: #4F46E5;
        color: white;
        border-radius: 8px;
        padding: 12px 24px;
        font-weight: bold;
        border: none;
        transition: all 0.3s;
    }
    .stButton>button:hover {
        background-color: #4338CA;
        transform: translateY(-2px);
    }
    .output-box {
        background-color: white;
        padding: 25px;
        border-radius: 12px;
        border-left: 6px solid #4F46E5;
        box-shadow: 0 4px 6px rgba(0,0,0,0.05);
        margin-bottom: 20px;
    }
    </style>
    """, unsafe_style_html=True)

# Helper Function: YouTube Link se Video ID nikalne ke liye
def extract_youtube_id(url):
    pattern = r'(?:https?:\/\/)?(?:www\.)?(?:youtube\.com\/(?:[^\/\n\s]+\/\S+\/|(?:v|e(?:mbed)?)\/|\S+\?v=)|youtu\.be\/)([a-zA-Z0-9_-]{11})'
    match = re.search(pattern, url)
    return match.group(1) if match else None

# Helper Function: YouTube Video se Transcript (Text) nikalne ke liye
def get_youtube_transcript(video_id):
    try:
        # Pehle English, phir Hindi aur baaki languages try karega
        transcript_list = YouTubeTranscriptApi.get_transcript(video_id, languages=['en', 'hi', 'en-IN'])
        transcript_text = " ".join([item['text'] for item in transcript_list])
        return transcript_text
    except Exception as e:
        st.error("❌ Is video ka transcript nahi nikal paya. Ho sakta hai is video par Subtitles/Captions disabled hon. Kripya manual text paste karein.")
        return None

# Sidebar - API Configuration
st.sidebar.title("⚙️ Configuration")
st.sidebar.markdown("Google AI Studio se apni API key nikal kar yahan dalein.")
api_key = st.sidebar.text_input("Enter Gemini API Key", type="password")

# Base System Prompt to train Gemini for high-quality content copywriting
SYSTEM_PROMPT = """
You are an expert Social Media Manager and Growth Hacker. Your job is to take long-form content (like transcripts, blogs, or essays) and repurpose it into highly engaging, platform-specific content.
Always follow these rules:
1. Maintain the core message and insights of the original text.
2. Adapt the tone to fit the specific social media platform requested.
3. Use high-converting hooks and formatting (bullet points, short sentences).
4. Do not mention that you are an AI. Deliver direct, copy-paste-ready results.
"""

def generate_repurposed_content(source_text, platform, tone):
    if not api_key:
        st.sidebar.error("⚠️ Please enter your Gemini API Key first!")
        return None
    
    try:
        # Configure Gemini API
        genai.configure(api_key=api_key)
        
        # Using gemini-1.5-flash for speed and large context support
        model = genai.GenerativeModel(
            model_name="gemini-1.5-flash",
            system_instruction=SYSTEM_PROMPT
        )
        
        # Platform specific internal prompts
        platform_prompts = {
            "LinkedIn Post": f"Analyze the source text and create 2 highly professional LinkedIn posts. One should be a story-driven post, and the other should be a key-takeaways post with bullet points. Tone should be {tone}. Include relevant hashtags.",
            
            "Twitter/X Thread": f"Convert the source text into an engaging Twitter/X thread of 4-6 tweets. Tweet 1 must have a massive hook to grab attention. Every tweet should connect smoothly and end with a call to action or final thought. Tone: {tone}.",
            
            "Instagram Reels Script": f"Create a short-form video script (under 60 seconds) based on this text. Provide a strong Hook (0-3s), Core Content Body (3-45s), and a clear Call to Action (45-60s). Include visual suggestions in brackets [like this] for the creator. Tone: {tone}."
        }
        
        full_prompt = f"{platform_prompts[platform]}\n\nSource Content:\n{source_text}"
        
        with st.spinner(f"Generating your {platform}... ✨"):
            response = model.generate_content(full_prompt)
            return response.text
            
    except Exception as e:
        st.error(f"AI Error: {str(e)}")
        return None

# Main UI App Layout
st.title("🚀 Smart AI Content Repurposer Pro")
st.markdown("Bade blogs, video transcripts, ya direct **YouTube Links** ko ek click mein LinkedIn, Twitter, aur Reels ke viral content mein badlein.")
st.write("---")

# Layout splitting: Left side Input, Right side Options
col1, col2 = st.columns([2, 1])

final_source_text = ""

with col1:
    st.subheader("📥 Input Content Source")
    
    # User ko choice dena ki link use karna hai ya manual text
    input_type = st.radio("Content kaise provide karna chahte hain?", ["YouTube Video Link", "Paste Raw Text/Transcript"])
    
    if input_type == "YouTube Video Link":
        youtube_url = st.text_input(
            "YouTube Video URL enter karein:",
            placeholder="https://www.youtube.com/watch?v=xxxxxx"
        )
        if youtube_url:
            video_id = extract_youtube_id(youtube_url)
            if video_id:
                with st.spinner("Fetching transcript from YouTube video... 📥"):
                    final_source_text = get_youtube_transcript(video_id)
                    if final_source_text:
                        st.success("✅ YouTube Transcript successfully fetch ho gaya hai!")
                        with st.expander("Fetch kiya hua text dekhein"):
                            st.write(final_source_text[:1000] + "...") # Pehle 1000 characters preview ke liye
            else:
                st.error("❌ Kripya ek valid YouTube URL enter karein.")
                
    else:
        manual_text = st.text_area(
            "Blog post, transcript, ya article yahan paste karein:",
            height=300,
            placeholder="Yahan apna bada content dalein (Supports up to 100,000+ words)..."
        )
        final_source_text = manual_text

with col2:
    st.subheader("🎯 Target Settings")
    target_platform = st.selectbox(
        "Platform Chunein:",
        ["LinkedIn Post", "Twitter/X Thread", "Instagram Reels Script"]
    )
    
    content_tone = st.selectbox(
        "Tone / Style:",
        ["Professional & Educational", "Casual & Witty", "Bold & Motivational", "Analytical & Data-Driven"]
    )
    
    generate_btn = st.button("Generate Content 🔥", use_container_width=True)

st.write("---")

# Output Section
if generate_btn:
    if not final_source_text or final_source_text.strip() == "":
        st.warning("⚠️ Kripya pehle koi content paste karein ya valid YouTube link dalein!")
    else:
        output = generate_repurposed_content(final_source_text, target_platform, content_tone)
        
        if output:
            st.subheader(f"✨ Repurposed Content for {target_platform}")
            
            # Displaying in a premium UI block
            st.markdown(f'<div class="output-box">', unsafe_style_html=True)
            st.markdown(output)
            st.markdown('</div>', unsafe_style_html=True)
            
            st.info("💡 Tip: Aap upar diye gaye text ko direct copy karke apne social media par use kar sakte hain!")

          
