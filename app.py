import streamlit as st
import yt_dlp
import youtube_transcript_api
import os

# --- APP LAYOUT CONFIG ---
st.set_page_config(
    page_title="Universal Media Downloader & Extractor",
    page_icon="📥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- BACKEND ENGINES ---
def download_media(url, download_type):
    """
    Handles secure media extraction from YouTube, Instagram, TikTok, and Facebook.
    Saves to virtual memory buffer to deliver clean native browser download stream.
    """
    outtmpl = 'downloads/%(title)s.%(ext)s'
    
    if download_type == "Audio Only (MP3)":
        ydl_opts = {
            'format': 'bestaudio/best',
            'outtmpl': outtmpl,
            'quiet': True,
            'no_warnings': True,
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '192',
            }],
        }
    else:
        # Video Download (Best combination)
        ydl_opts = {
            'format': 'bestvideo+bestaudio/best',
            'outtmpl': outtmpl,
            'quiet': True,
            'no_warnings': True,
        }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)
            
            # Handling extension shifts if audio conversion altered the file
            if download_type == "Audio Only (MP3)":
                filename = os.path.splitext(filename)[0] + ".mp3"
                
            return filename
    except Exception as e:
        st.error(f"Media Engine Error: {str(e)}")
        return None

def extract_youtube_transcript(url):
    """
    Extracts high-fidelity text transcripts from standalone videos or Shorts URLs.
    """
    video_id = None
    if "shorts/" in url:
        video_id = url.split("shorts/")[1].split("?")[0]
    elif "v=" in url:
        video_id = url.split("v=")[1].split("&")[0]
    elif "youtu.be/" in url:
        video_id = url.split("youtu.be/")[1].split("?")[0]
        
    if not video_id:
        return "[Error: Could not parse valid Video ID from the provided URL]"

    try:
        # Primary lookup for English tracks
        track = youtube_transcript_api.YouTubeTranscriptApi.get_transcript(video_id, languages=['en', 'en-US'])
        return " ".join([chunk['text'] for chunk in track])
    except Exception:
        try:
            # Secondary fallback to auto-generated native profile
            track = youtube_transcript_api.YouTubeTranscriptApi.get_transcript(video_id)
            return " ".join([chunk['text'] for chunk in track])
        except Exception:
            return "[Notice: YouTube has blocked access or captions are completely unavailable for this media reference.]"


# --- APPLICATION INTERFACE (NATIVE DASHBOARD) ---
st.title("📥 Universal Media Downloader & Hub")
st.caption("All-in-one elite utility to fetch video, audio, and transcripts from major web ecosystems.")

# Creating structural operational zones via tabs
tab_download, tab_transcript = st.tabs(["🚀 Media Downloader", "📄 YT Transcript Extractor"])

# ZONE 1: UNIVERSAL MEDIA DOWNLOADER
with tab_download:
    st.subheader("Download Engine")
    media_url = st.text_input("Paste Media URL", placeholder="Paste YouTube, Instagram, TikTok, or Facebook link here...")
    
    col_format, col_action = st.columns([2, 1])
    with col_format:
        format_choice = st.selectbox("Select Target Format Profile", ["Video (Best Quality)", "Audio Only (MP3)"])
    with col_action:
        st.write(" ") # alignment spacer
        st.write(" ") 
        process_btn = st.button("⚡ Process Stream Pipeline", use_container_width=True, type="primary")

    if process_btn:
        if not media_url.strip():
            st.warning("Please provide a valid asset URL reference.")
        else:
            with st.spinner("Downloading stream assets securely to processing pipeline..."):
                file_path = download_media(media_url, format_choice)
                
                if file_path and os.path.exists(file_path):
                    st.success("✨ Stream assets compiled successfully!")
                    with open(file_path, "rb") as f:
                        st.download_button(
                            label="💾 Save File to Device Storage",
                            data=f,
                            file_name=os.path.basename(file_path),
                            mime="application/octet-stream",
                            use_container_width=True
                        )
                    # Clean up file post extraction to save space
                    try:
                        os.remove(file_path)
                    except Exception:
                        pass

# ZONE 2: TRANSCRIPT HUB
with tab_transcript:
    st.subheader("YouTube Transcript Engine")
    yt_url = st.text_input("Enter YouTube Video or Short Link", placeholder="https://www.youtube.com/watch?v=... or https://youtube.com/shorts/...")
    extract_btn = st.button("🔍 Run High-Speed Script Extraction", type="secondary")

    if extract_btn:
        if not yt_url.strip():
            st.warning("Please pass a valid YouTube network address.")
        else:
            with st.spinner("Decoding timeline transcript metrics..."):
                transcript_text = extract_youtube_transcript(yt_url)
                
                if "[Error" in transcript_text or "[Notice" in transcript_text:
                    st.error(transcript_text)
                else:
                    st.success("✅ Script processed fully!")
                    
                    # Operations action panel
                    st.download_button(
                        label="📥 Download Script (.txt)",
                        data=transcript_text,
                        file_name="yt_extracted_script.txt",
                        mime="text/plain"
                    )
                    st.info("💡 Copy Shortcut: Tap inside the field below, press Ctrl+A then Ctrl+C to copy instantly.")
                    st.text_area("Unified Output Field", value=transcript_text, height=250)
