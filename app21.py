import streamlit as st
import random
import hashlib
import time
from gtts import gTTS
from io import BytesIO
import base64

# ---------------------------- Helper Functions ---------------------------- #
def generate_otp():
    return str(random.randint(1000, 9999))

def hash_vote(voter_id, vote):
    return hashlib.sha256(f"{voter_id}:{vote}".encode()).hexdigest()

def speak(text):
    tts = gTTS(text)
    mp3_fp = BytesIO()
    tts.write_to_fp(mp3_fp)
    mp3_fp.seek(0)
    audio_bytes = mp3_fp.read()
    b64 = base64.b64encode(audio_bytes).decode()
    audio_html = f'<audio autoplay="autoplay" hidden><source src="data:audio/mp3;base64,{b64}" type="audio/mp3"></audio>'
    st.markdown(audio_html, unsafe_allow_html=True)

def add_vote_to_blockchain(voter_id, vote):
    block = {
        "voter_id": voter_id,
        "vote": vote,
        "hash": hash_vote(voter_id, vote),
        "timestamp": time.time()
    }
    blockchain.append(block)

# ---------------------------- Session Init ---------------------------- #
def init():
    if "logged_in" not in st.session_state:
        st.session_state.logged_in = False
    if "current_user" not in st.session_state:
        st.session_state.current_user = None
    if "otp_sent" not in st.session_state:
        st.session_state.otp_sent = False
    if "otp_code" not in st.session_state:
        st.session_state.otp_code = ""
    if "voted_users" not in st.session_state:
        st.session_state.voted_users = set()
    if "vote_complete" not in st.session_state:
        st.session_state.vote_complete = False
    if "admin_logged_in" not in st.session_state:
        st.session_state.admin_logged_in = False

# ---------------------------- Admin Panel ---------------------------- #
def admin_panel():
    st.header("🔒 Admin Panel")
    if not st.session_state.admin_logged_in:
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        if st.button("Submit"):
            if username == "admin" and password == "admin123":
                st.success("Access granted!")
                st.session_state.admin_logged_in = True
            else:
                st.error("Invalid credentials")
    else:
        st.subheader("📊 Final Vote Count")
        results = {}
        for block in blockchain:
            results[block['vote']] = results.get(block['vote'], 0) + 1

        total_votes = sum(results.values())
        if results and total_votes > 0:
            for party, count in results.items():
                percent = int((count / total_votes) * 100)
                st.write(f"{party}: {count} votes")
                st.progress(percent)
        else:
            st.info("No votes yet.")

# ---------------------------- Voting Panel ---------------------------- #
def voting_panel(username):
    st.title("🗳️ Cast Your Vote")

    if username in st.session_state.voted_users:
        st.warning("You have already voted!")
        speak("You have already voted.")
        return

    parties = ["Sun Party ☀️", "Tree Party 🌳", "Star Party ⭐", "Ocean Party 🌊"]
    selected_party = st.radio("Choose your party", parties)

    if st.button("✅ Complete Vote"):
        votes[username] = selected_party
        add_vote_to_blockchain(username, selected_party)
        st.session_state.voted_users.add(username)
        st.success(f"Thank you {username}, your vote for {selected_party} has been recorded.")
        speak(f"Your vote for {selected_party} has been recorded")
        st.balloons()
        st.session_state.vote_complete = True
        time.sleep(3)
        st.session_state.logged_in = False
        st.session_state.otp_sent = False
        st.session_state.otp_code = ""
        st.session_state.current_user = None
        st.rerun()

# ---------------------------- OTP Auth ---------------------------- #
def otp_auth():
    st.title("🔐 Secure Voting Login")
    username = st.text_input("Enter your Voter ID")

    if st.button("Send OTP"):
        otp = generate_otp()
        st.session_state.otp_code = otp
        st.session_state.otp_sent = True
        st.session_state.current_user = username
        st.success(f"OTP has been sent to your registered device: {otp}")  # Simulated OTP
        speak(f"Your one time password is {otp}")

    if st.session_state.otp_sent:
        user_otp = st.text_input("Enter OTP")
        if st.button("Continue"):
            if user_otp == st.session_state.otp_code:
                st.success("OTP verified! Proceeding to vote...")
                st.session_state.logged_in = True
            else:
                st.error("Incorrect OTP")

# ---------------------------- Main Function ---------------------------- #
def main():
    st.set_page_config(page_title="Secure Vote App", layout="centered")
    init()

    st.markdown("## 🗳️ Blockchain Based Secure Voting System")
    page = st.sidebar.selectbox("Choose Page", ["User Panel", "Admin Panel"])

    if page == "User Panel":
        if not st.session_state.logged_in:
            otp_auth()
        else:
            voting_panel(st.session_state.current_user)
    else:
        admin_panel()

# ---------------------------- Global Variables ---------------------------- #
votes = {}
blockchain = []

# ---------------------------- Run App ---------------------------- #
if __name__ == "__main__":
    main()
