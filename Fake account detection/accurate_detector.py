import streamlit as st
import re

# Page config
st.set_page_config(
    page_title="Instagram Fake Account Detector",
    page_icon="📱",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #87CEEB;
        text-align: center;
        margin-bottom: 2rem;
        font-weight: bold;
    }
    .fake-account {
        background: linear-gradient(135deg, #ff6b6b 0%, #ee5a24 100%);
        padding: 1.5rem;
        border-radius: 15px;
        color: white;
        text-align: center;
        margin: 1rem 0;
    }
    .real-account {
        background: linear-gradient(135deg, #00d2d3 0%, #54a0ff 100%);
        padding: 1.5rem;
        border-radius: 15px;
        color: white;
        text-align: center;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

class AccurateDetector:
    def __init__(self):
        # Known real accounts (celebrities, brands, verified)
        self.verified_real = {
            'cristiano', 'selenagomez', 'kyliejenner', 'leomessi', 'therock',
            'arianagrande', 'kimkardashian', 'beyonce', 'justinbieber', 'taylorswift',
            'instagram', 'nasa', 'natgeo', 'nike', 'cocacola', 'apple', 'google',
            'microsoft', 'amazon', 'netflix', 'spotify', 'youtube', 'facebook'
        }
        
        # Expanded fake patterns
        self.fake_patterns = [
            'bot', 'fake', 'spam', 'follow4follow', 'f4f', 'followback',
            'insta_official', 'verified_account', 'real_account', 'official_page',
            'follow_me', 'followme', 'get_followers', 'buy_followers', 'free_followers',
            'like4like', 'l4l', 'sub4sub', 'subscribe', 'promo', 'promotion',
            'marketing', 'business_', 'shop_', 'store_', 'sell_', 'buy_',
            'win_', 'prize_', 'giveaway_', 'contest_', 'free_', 'cheap_'
        ]
    
    def detect_account(self, username, followers=0, following=0, posts=0, 
                      bio_length=0, has_profile_pic=True, is_private=False):
        
        username_clean = username.replace('@', '').lower().strip()
        fake_score = 0
        reasons = []
        
        # Check if verified real account
        if username_clean in self.verified_real:
            return False, ["✅ Verified celebrity/brand account"], 95
        
        # Check obvious fake patterns
        for pattern in self.fake_patterns:
            if pattern in username_clean:
                fake_score += 50
                reasons.append(f"❌ Contains fake indicator: '{pattern}'")
        
        # Username analysis - more aggressive
        if re.search(r'\d{4,}$', username_clean):  # Ends with 4+ numbers
            fake_score += 30
            reasons.append("❌ Username ends with many numbers (bot pattern)")
        
        if re.search(r'\d{8,}', username_clean):  # Contains 8+ consecutive numbers
            fake_score += 35
            reasons.append("❌ Username contains too many numbers")
        
        if len(username_clean) > 25:
            fake_score += 20
            reasons.append("❌ Extremely long username")
        
        if username_clean.count('_') > 2:
            fake_score += 25
            reasons.append("❌ Too many underscores")
        
        # Check for random character patterns
        if re.search(r'[a-z]{1,3}\d{3,}[a-z]{1,3}', username_clean):
            fake_score += 30
            reasons.append("❌ Random character pattern detected")
        
        # Metrics analysis (only if provided)
        if followers > 0 or following > 0 or posts > 0:
            # More aggressive ratio checking
            if following > 0:
                ratio = followers / following
                if ratio < 0.05 and following > 1000:  # Poor ratio
                    fake_score += 35
                    reasons.append(f"❌ Poor follower ratio: {followers}/{following}")
                elif ratio < 0.1 and following > 2000:
                    fake_score += 25
                    reasons.append(f"❌ Suspicious follower ratio: {followers}/{following}")
            
            # Mass following behavior - lower threshold
            if following > 5000:
                fake_score += 30
                reasons.append(f"❌ Following too many accounts: {following}")
            elif following > 2000:
                fake_score += 20
                reasons.append(f"❌ Following many accounts: {following}")
            
            # No posts but followers
            if posts == 0 and followers > 1000:
                fake_score += 25
                reasons.append("❌ No posts but has followers")
            elif posts == 0 and followers > 100:
                fake_score += 15
                reasons.append("❌ No posts but some followers")
            
            # Very few followers but following many - lower threshold
            if followers < 50 and following > 1000:
                fake_score += 30
                reasons.append("❌ Few followers but following many")
            elif followers < 100 and following > 500:
                fake_score += 20
                reasons.append("❌ Low followers, high following")
            
            # New followers check
            if followers == 0 and following > 100:
                fake_score += 25
                reasons.append("❌ No followers but following others")
            
            # Suspicious activity patterns
            if posts > 0 and followers == 0:
                fake_score += 20
                reasons.append("❌ Has posts but no followers")
        
        # Profile completeness - more aggressive
        if not has_profile_pic:
            if followers > 100:
                fake_score += 20
                reasons.append("❌ No profile picture despite followers")
            elif following > 500:
                fake_score += 15
                reasons.append("❌ No profile picture but following many")
            else:
                fake_score += 10
                reasons.append("❌ No profile picture")
        
        # Bio analysis
        if bio_length == 0:
            fake_score += 15
            reasons.append("❌ Empty bio")
        
        # Private account patterns
        if is_private and followers < 50:
            fake_score += 10
            reasons.append("❌ Private account with few followers")
        
        # Calculate confidence
        confidence = min(fake_score, 95)
        is_fake = fake_score >= 25  # Lower threshold
        
        # Add positive indicators if not fake
        if not is_fake:
            if followers > following and followers > 100:
                reasons.append("✅ More followers than following")
            if posts > 50:
                reasons.append("✅ Active posting history")
            if bio_length > 20:
                reasons.append("✅ Has detailed bio")
            if has_profile_pic:
                reasons.append("✅ Has profile picture")
            if not any(pattern in username_clean for pattern in self.fake_patterns):
                reasons.append("✅ Normal username pattern")
        
        return is_fake, reasons, confidence

def main():
    st.markdown('<h1 class="main-header">📱 Instagram Fake Account Detector</h1>', unsafe_allow_html=True)
    
    detector = AccurateDetector()
    
    st.markdown("### 🔍 Enter Instagram Account Details")
    
    username = st.text_input("Instagram Username", placeholder="Enter username without @")
    
    if username:
        st.markdown("### 📊 Account Metrics (Optional - for better accuracy)")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            followers = st.number_input("Followers", min_value=0, value=0)
        with col2:
            following = st.number_input("Following", min_value=0, value=0)
        with col3:
            posts = st.number_input("Posts", min_value=0, value=0)
        
        col4, col5, col6 = st.columns(3)
        with col4:
            bio_length = st.number_input("Bio Length", min_value=0, value=0)
        with col5:
            has_profile_pic = st.selectbox("Profile Picture", [True, False], 
                                         format_func=lambda x: "Yes" if x else "No")
        with col6:
            is_private = st.selectbox("Private Account", [False, True], 
                                    format_func=lambda x: "Yes" if x else "No")
        
        if st.button("🔍 Analyze Account", type="primary"):
            is_fake, reasons, confidence = detector.detect_account(
                username, followers, following, posts, bio_length, has_profile_pic, is_private
            )
            
            st.markdown("---")
            
            # Display result
            if is_fake:
                st.markdown(f"""
                <div class="fake-account">
                    <h2>❌ FAKE ACCOUNT DETECTED</h2>
                    <h3>@{username}</h3>
                    <p>Confidence: {confidence}%</p>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class="real-account">
                    <h2>✅ REAL ACCOUNT</h2>
                    <h3>@{username}</h3>
                    <p>Appears legitimate</p>
                </div>
                """, unsafe_allow_html=True)
                st.balloons()
            
            # Display reasons
            st.markdown("### 📋 Analysis Details")
            
            if reasons:
                for i, reason in enumerate(reasons, 1):
                    if "❌" in reason:
                        st.error(f"{i}. {reason}")
                    elif "✅" in reason:
                        st.success(f"{i}. {reason}")
                    else:
                        st.info(f"{i}. {reason}")
            
            # Test some examples
            st.markdown("---")
            st.markdown("### 🧪 Test These Examples:")
            
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.write("**Real:** cristiano")
            with col2:
                st.write("**Real:** john_smith")
            with col3:
                st.write("**Fake:** bot_spam_123456")
            with col4:
                st.write("**Fake:** follow4follow_official")

if __name__ == "__main__":
    main()