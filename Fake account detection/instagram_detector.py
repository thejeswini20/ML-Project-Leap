import streamlit as st
import pandas as pd
import numpy as np
import re
from datetime import datetime
import plotly.express as px
import plotly.graph_objects as go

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
    .reason-box {
        background: #f8f9fa;
        padding: 1rem;
        border-left: 4px solid #87CEEB;
        margin: 0.5rem 0;
        border-radius: 5px;
    }
</style>
""", unsafe_allow_html=True)

class InstagramFakeDetector:
    def __init__(self):
        # Known fake account patterns
        self.fake_patterns = {
            'suspicious_usernames': [
                'user', 'account', 'profile', 'insta', 'follow', 'like', 'official',
                'real', 'verified', 'admin', 'support', 'help', 'service'
            ],
            'fake_indicators': [
                'bot', 'fake', 'spam', 'promo', 'ad', 'marketing', 'business',
                'shop', 'store', 'buy', 'sell', 'cheap', 'free', 'win', 'prize'
            ]
        }
        
        # Real account database (sample)
        self.real_accounts = {
            'cristiano': {'followers': 615000000, 'following': 560, 'posts': 3500, 'verified': True, 'type': 'celebrity'},
            'selenagomez': {'followers': 430000000, 'following': 230, 'posts': 1800, 'verified': True, 'type': 'celebrity'},
            'kyliejenner': {'followers': 400000000, 'following': 120, 'posts': 7200, 'verified': True, 'type': 'celebrity'},
            'leomessi': {'followers': 500000000, 'following': 290, 'posts': 900, 'verified': True, 'type': 'celebrity'},
            'therock': {'followers': 390000000, 'following': 650, 'posts': 7800, 'verified': True, 'type': 'celebrity'},
            'arianagrande': {'followers': 380000000, 'following': 720, 'posts': 5000, 'verified': True, 'type': 'celebrity'},
            'kimkardashian': {'followers': 360000000, 'following': 120, 'posts': 5200, 'verified': True, 'type': 'celebrity'},
            'beyonce': {'followers': 320000000, 'following': 0, 'posts': 2100, 'verified': True, 'type': 'celebrity'},
            'justinbieber': {'followers': 290000000, 'following': 2100, 'posts': 6800, 'verified': True, 'type': 'celebrity'},
            'taylorswift': {'followers': 270000000, 'following': 0, 'posts': 800, 'verified': True, 'type': 'celebrity'},
            'instagram': {'followers': 650000000, 'following': 50, 'posts': 8000, 'verified': True, 'type': 'official'},
            'nasa': {'followers': 90000000, 'following': 70, 'posts': 4500, 'verified': True, 'type': 'organization'},
            'natgeo': {'followers': 280000000, 'following': 200, 'posts': 15000, 'verified': True, 'type': 'media'},
            'nike': {'followers': 300000000, 'following': 150, 'posts': 1200, 'verified': True, 'type': 'brand'},
            'cocacola': {'followers': 2800000, 'following': 1500, 'posts': 3200, 'verified': True, 'type': 'brand'}
        }
        
        # Only obvious fake account patterns
        self.fake_accounts = {
            'follow4follow_official': {'reason': 'Follow-for-follow scheme'},
            'bot_spam_123456': {'reason': 'Obviously bot account'},
            'fake_verified_account': {'reason': 'Fake verification claim'},
            'win_free_prizes_now': {'reason': 'Scam/prize account'},
            'buy_followers_cheap': {'reason': 'Follower selling service'}
        }
    
    def analyze_username(self, username):
        """Analyze username for suspicious patterns"""
        username_lower = username.lower()
        suspicious_score = 0
        reasons = []
        
        # Only flag very obvious fake patterns
        if re.search(r'\d{6,}$', username):  # 6+ numbers at end
            suspicious_score += 3
            reasons.append("Username ends with many numbers (bot-like pattern)")
        
        # Only check for very obvious fake keywords
        obvious_fake = ['bot', 'fake', 'spam', 'follow4follow', 'f4f']
        for keyword in obvious_fake:
            if keyword in username_lower:
                suspicious_score += 4
                reasons.append(f"Contains obvious fake indicator: '{keyword}'")
        
        # Check for impersonation attempts
        if 'official' in username_lower and 'real' in username_lower:
            suspicious_score += 3
            reasons.append("Possible impersonation attempt")
        
        return suspicious_score, reasons
    
    def analyze_account_metrics(self, followers, following, posts):
        """Analyze account metrics for fake patterns"""
        suspicious_score = 0
        reasons = []
        
        # Only flag extreme cases
        if following > 0:
            ratio = followers / following
            if ratio < 0.05 and following > 2000:  # Very extreme ratio
                suspicious_score += 2
                reasons.append(f"Extremely poor follower ratio ({followers}/{following})")
        
        # Only flag very suspicious following patterns
        if following > 10000:  # Very high following count
            suspicious_score += 2
            reasons.append("Following excessive accounts (likely bot)")
        
        # Only flag if completely inactive with many followers
        if posts == 0 and followers > 5000:
            suspicious_score += 2
            reasons.append("No posts but many followers (suspicious)")
        
        # Only flag extreme cases
        if followers < 10 and following > 1000:
            suspicious_score += 2
            reasons.append("Very few followers but following many (bot pattern)")
        
        return suspicious_score, reasons
    
    def detect_fake_account(self, username, followers=0, following=0, posts=0, bio_length=0, has_profile_pic=True, is_private=False):
        """Main detection function"""
        username_clean = username.replace('@', '').lower()
        
        # Check if it's a known real account
        if username_clean in self.real_accounts:
            return False, ["✅ Verified real account in database"], self.real_accounts[username_clean]
        
        # Check if it's a known fake pattern
        if username_clean in self.fake_accounts:
            return True, [f"❌ {self.fake_accounts[username_clean]['reason']}"], None
        
        total_score = 0
        all_reasons = []
        
        # Analyze username
        username_score, username_reasons = self.analyze_username(username_clean)
        total_score += username_score
        all_reasons.extend(username_reasons)
        
        # Analyze metrics
        metrics_score, metrics_reasons = self.analyze_account_metrics(followers, following, posts)
        total_score += metrics_score
        all_reasons.extend(metrics_reasons)
        
        # Only flag obvious red flags
        if not has_profile_pic and followers > 1000:
            total_score += 1
            all_reasons.append("No profile picture despite many followers")
        
        # Determine if fake based on higher threshold
        is_fake = total_score >= 6  # Higher threshold to reduce false positives
        
        return is_fake, all_reasons, None

def main():
    st.markdown('<h1 class="main-header">📱 Instagram Fake Account Detector</h1>', unsafe_allow_html=True)
    
    detector = InstagramFakeDetector()
    
    st.markdown("### 🔍 Enter Instagram Account Details")
    
    username = st.text_input("Instagram Username", placeholder="e.g., cristiano, user123456, fake_account_")
    

    
    if username:
        st.markdown("### 📊 Account Metrics (Optional)")
        
        col_a, col_b, col_c = st.columns(3)
        with col_a:
            followers = st.number_input("Followers", min_value=0, value=0)
        with col_b:
            following = st.number_input("Following", min_value=0, value=0)
        with col_c:
            posts = st.number_input("Posts", min_value=0, value=0)
        
        col_d, col_e, col_f = st.columns(3)
        with col_d:
            bio_length = st.number_input("Bio Length", min_value=0, value=0)
        with col_e:
            has_profile_pic = st.selectbox("Profile Picture", [True, False], format_func=lambda x: "Yes" if x else "No")
        with col_f:
            is_private = st.selectbox("Private Account", [False, True], format_func=lambda x: "Yes" if x else "No")
    
    if username and st.button("🔍 Analyze Account", type="primary"):
        is_fake, reasons, account_data = detector.detect_fake_account(
            username, followers, following, posts, bio_length, has_profile_pic, is_private
        )
        
        st.markdown("---")
        
        # Display result
        if is_fake:
            st.markdown(f"""
            <div class="fake-account">
                <h2>❌ FAKE ACCOUNT DETECTED</h2>
                <h3>@{username}</h3>
                <p>This account shows multiple indicators of being fake or suspicious</p>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class="real-account">
                <h2>✅ REAL ACCOUNT</h2>
                <h3>@{username}</h3>
                <p>This account appears to be legitimate</p>
            </div>
            """, unsafe_allow_html=True)
            st.balloons()
        
        # Show confidence level
        if not account_data:  # Only show for non-verified accounts
            confidence = "High" if len(reasons) >= 3 else "Medium" if len(reasons) >= 1 else "Low"
            st.info(f"**Detection Confidence:** {confidence}")
        
        # Display reasons
        st.markdown("### 📋 Analysis Details")
        
        if account_data:
            st.success(f"**Verified Account Data:**")
            st.write(f"• Followers: {account_data['followers']:,}")
            st.write(f"• Following: {account_data['following']:,}")
            st.write(f"• Posts: {account_data['posts']:,}")
            st.write(f"• Account Type: {account_data['type'].title()}")
            st.write(f"• Verified: {'Yes' if account_data['verified'] else 'No'}")
        
        if reasons:
            for i, reason in enumerate(reasons, 1):
                if reason.startswith("❌"):
                    st.error(f"{i}. {reason}")
                elif reason.startswith("✅"):
                    st.success(f"{i}. {reason}")
                else:
                    st.warning(f"{i}. ⚠️ {reason}")
        else:
            if not is_fake:
                st.success("✅ No suspicious indicators found - appears to be a legitimate account")
            else:
                st.info("ℹ️ Account flagged based on database patterns")
        
        # Additional insights
        if is_fake:
            st.markdown("### 🚨 Why This Account is Likely Fake:")
            fake_indicators = [
                "🤖 **Obvious bot patterns** - Contains 'bot', 'spam', 'fake' in username",
                "📊 **Extreme metrics** - Following 10,000+ accounts or very poor ratios",
                "🔄 **Mass following schemes** - Follow4follow or similar patterns",
                "⚠️ **Clear impersonation** - Fake official/verified claims",
                "🎯 **Scam indicators** - Prize/giveaway/selling followers"
            ]
            
            for indicator in fake_indicators:
                st.markdown(f"• {indicator}")
        
        else:
            st.markdown("### ✅ Why This Account Appears Real:")
            real_indicators = [
                "👤 **Normal username** - Personal names, even with numbers are OK",
                "📊 **Reasonable metrics** - Normal follower/following patterns",
                "🔄 **Human behavior** - Not following excessive accounts",
                "✅ **No red flags** - Doesn't match obvious fake patterns",
                "📱 **Personal account** - Appears to be genuine individual"
            ]
            
            for indicator in real_indicators:
                st.markdown(f"• {indicator}")
    
    # Footer
    st.markdown("---")
    st.markdown("### 📚 How It Works")
    st.info("""
    **Updated Algorithm (Less Strict):**
    • **Verified Database** - Checks against known real celebrity/brand accounts
    • **Obvious Fake Patterns** - Only flags clear bot/spam indicators
    • **Extreme Metrics** - Only flags very suspicious follower/following ratios
    • **High Threshold** - Requires multiple red flags to mark as fake
    • **Personal Accounts** - Normal usernames with numbers are considered real
    """)

if __name__ == "__main__":
    main()