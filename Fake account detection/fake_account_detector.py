import streamlit as st
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
# from sklearn.neural_network import MLPClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import seaborn as sns
import matplotlib.pyplot as plt

# Page config
st.set_page_config(
    page_title="Fake Account Detector",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
        font-weight: bold;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin: 0.5rem 0;
    }
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 20px;
        padding: 0.5rem 2rem;
        font-weight: bold;
    }
    .sidebar .sidebar-content {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
    }
</style>
""", unsafe_allow_html=True)

class FakeAccountDetector:
    def __init__(self):
        self.models = {
            'Logistic Regression': LogisticRegression(random_state=42),
            'Random Forest': RandomForestClassifier(n_estimators=100, random_state=42),
            'SVM': SVC(kernel='rbf', random_state=42),
            # 'Neural Network': MLPClassifier(hidden_layer_sizes=(100, 50), max_iter=1000, random_state=42)
        }
        self.scaler = StandardScaler()
        self.trained_models = {}
        self.feature_names = [
            'profile_pic', 'nums_length_username', 'fullname_words', 'nums_length_fullname',
            'name_username', 'description_length', 'external_URL', 'private',
            'posts', 'followers', 'follows', 'follower_following_ratio'
        ]
    
    def generate_sample_data(self, n_samples=1000):
        """Generate realistic sample data for demonstration"""
        np.random.seed(42)
        
        data = []
        for i in range(n_samples):
            # Generate features for fake accounts (label = 1)
            if i < n_samples // 2:
                profile_pic = np.random.choice([0, 1], p=[0.7, 0.3])  # Less likely to have profile pic
                nums_length_username = np.random.randint(5, 15)  # More numbers in username
                fullname_words = np.random.randint(1, 3)  # Fewer words in full name
                nums_length_fullname = np.random.randint(3, 10)  # More numbers in full name
                name_username = np.random.choice([0, 1], p=[0.8, 0.2])  # Less similarity
                description_length = np.random.randint(0, 50)  # Shorter descriptions
                external_URL = np.random.choice([0, 1], p=[0.9, 0.1])  # Less likely to have URL
                private = np.random.choice([0, 1], p=[0.3, 0.7])  # More likely to be private
                posts = np.random.randint(0, 20)  # Fewer posts
                followers = np.random.randint(0, 100)  # Fewer followers
                follows = np.random.randint(100, 2000)  # Follow many people
                follower_following_ratio = followers / (follows + 1)
                label = 1  # Fake
            
            # Generate features for real accounts (label = 0)
            else:
                profile_pic = np.random.choice([0, 1], p=[0.1, 0.9])  # More likely to have profile pic
                nums_length_username = np.random.randint(0, 8)  # Fewer numbers in username
                fullname_words = np.random.randint(2, 5)  # More words in full name
                nums_length_fullname = np.random.randint(0, 5)  # Fewer numbers in full name
                name_username = np.random.choice([0, 1], p=[0.3, 0.7])  # More similarity
                description_length = np.random.randint(20, 200)  # Longer descriptions
                external_URL = np.random.choice([0, 1], p=[0.4, 0.6])  # More likely to have URL
                private = np.random.choice([0, 1], p=[0.7, 0.3])  # Less likely to be private
                posts = np.random.randint(10, 500)  # More posts
                followers = np.random.randint(50, 1000)  # More followers
                follows = np.random.randint(50, 800)  # Follow reasonable number
                follower_following_ratio = followers / (follows + 1)
                label = 0  # Real
            
            data.append([
                profile_pic, nums_length_username, fullname_words, nums_length_fullname,
                name_username, description_length, external_URL, private,
                posts, followers, follows, follower_following_ratio, label
            ])
        
        columns = self.feature_names + ['fake']
        return pd.DataFrame(data, columns=columns)
    
    def train_models(self, X_train, y_train):
        """Train all models"""
        X_train_scaled = self.scaler.fit_transform(X_train)
        
        for name, model in self.models.items():
            model.fit(X_train_scaled, y_train)
            self.trained_models[name] = model
    
    def evaluate_models(self, X_test, y_test):
        """Evaluate all trained models"""
        X_test_scaled = self.scaler.transform(X_test)
        results = {}
        
        for name, model in self.trained_models.items():
            y_pred = model.predict(X_test_scaled)
            accuracy = accuracy_score(y_test, y_pred)
            results[name] = {
                'accuracy': accuracy,
                'predictions': y_pred,
                'classification_report': classification_report(y_test, y_pred, output_dict=True)
            }
        
        return results
    
    def predict_single(self, features, model_name='Random Forest'):
        """Predict for a single account"""
        features_scaled = self.scaler.transform([features])
        model = self.trained_models[model_name]
        prediction = model.predict(features_scaled)[0]
        probability = model.predict_proba(features_scaled)[0] if hasattr(model, 'predict_proba') else None
        return prediction, probability

def main():
    st.markdown('<h1 class="main-header">🔍 Fake Social Media Account Detector</h1>', unsafe_allow_html=True)
    
    # Initialize detector
    if 'detector' not in st.session_state:
        st.session_state.detector = FakeAccountDetector()
        st.session_state.data_loaded = False
        st.session_state.models_trained = False
    
    # Sidebar
    st.sidebar.title("🎛️ Control Panel")
    
    # Data section
    st.sidebar.header("📊 Data Management")
    if st.sidebar.button("Generate Sample Data"):
        with st.spinner("Generating sample data..."):
            st.session_state.df = st.session_state.detector.generate_sample_data(1000)
            st.session_state.data_loaded = True
        st.sidebar.success("Data generated successfully!")
    
    # Model training section
    st.sidebar.header("🤖 Model Training")
    if st.session_state.data_loaded and st.sidebar.button("Train All Models"):
        with st.spinner("Training models..."):
            df = st.session_state.df
            X = df.drop('fake', axis=1)
            y = df['fake']
            
            X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
            
            st.session_state.detector.train_models(X_train, y_train)
            st.session_state.results = st.session_state.detector.evaluate_models(X_test, y_test)
            st.session_state.X_test = X_test
            st.session_state.y_test = y_test
            st.session_state.models_trained = True
        
        st.sidebar.success("Models trained successfully!")
    
    # Main content
    tab1, tab2, tab3, tab4 = st.tabs(["📊 Data Overview", "📈 Model Performance", "🔍 Single Prediction", "📋 Feature Analysis"])
    
    with tab1:
        st.header("Dataset Overview")
        
        if st.session_state.data_loaded:
            df = st.session_state.df
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.markdown(f"""
                <div class="metric-card">
                    <h3>Total Accounts</h3>
                    <h2>{len(df)}</h2>
                </div>
                """, unsafe_allow_html=True)
            
            with col2:
                fake_count = df['fake'].sum()
                st.markdown(f"""
                <div class="metric-card">
                    <h3>Fake Accounts</h3>
                    <h2>{fake_count}</h2>
                </div>
                """, unsafe_allow_html=True)
            
            with col3:
                real_count = len(df) - fake_count
                st.markdown(f"""
                <div class="metric-card">
                    <h3>Real Accounts</h3>
                    <h2>{real_count}</h2>
                </div>
                """, unsafe_allow_html=True)
            
            with col4:
                fake_percentage = (fake_count / len(df)) * 100
                st.markdown(f"""
                <div class="metric-card">
                    <h3>Fake Percentage</h3>
                    <h2>{fake_percentage:.1f}%</h2>
                </div>
                """, unsafe_allow_html=True)
            
            # Distribution plot
            fig = px.pie(values=[real_count, fake_count], names=['Real', 'Fake'], 
                        title="Account Distribution", color_discrete_sequence=['#2E8B57', '#DC143C'])
            st.plotly_chart(fig, use_container_width=True)
            
            # Feature correlation heatmap
            st.subheader("Feature Correlation Matrix")
            corr_matrix = df.corr()
            fig, ax = plt.subplots(figsize=(12, 8))
            sns.heatmap(corr_matrix, annot=True, cmap='coolwarm', center=0, ax=ax)
            st.pyplot(fig)
            
            # Data table
            st.subheader("Sample Data")
            st.dataframe(df.head(10), use_container_width=True)
        
        else:
            st.info("👆 Click 'Generate Sample Data' in the sidebar to load the dataset.")
    
    with tab2:
        st.header("Model Performance Comparison")
        
        if st.session_state.models_trained:
            results = st.session_state.results
            
            # Accuracy comparison
            accuracies = {name: result['accuracy'] for name, result in results.items()}
            
            fig = px.bar(x=list(accuracies.keys()), y=list(accuracies.values()),
                        title="Model Accuracy Comparison", color=list(accuracies.values()),
                        color_continuous_scale='viridis')
            fig.update_layout(xaxis_title="Models", yaxis_title="Accuracy")
            st.plotly_chart(fig, use_container_width=True)
            
            # Detailed metrics
            st.subheader("Detailed Performance Metrics")
            
            for model_name, result in results.items():
                with st.expander(f"📊 {model_name} - Accuracy: {result['accuracy']:.3f}"):
                    report = result['classification_report']
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.write("**Classification Report:**")
                        st.write(f"Precision (Real): {report['0']['precision']:.3f}")
                        st.write(f"Recall (Real): {report['0']['recall']:.3f}")
                        st.write(f"F1-Score (Real): {report['0']['f1-score']:.3f}")
                    
                    with col2:
                        st.write("**Fake Account Detection:**")
                        st.write(f"Precision (Fake): {report['1']['precision']:.3f}")
                        st.write(f"Recall (Fake): {report['1']['recall']:.3f}")
                        st.write(f"F1-Score (Fake): {report['1']['f1-score']:.3f}")
                    
                    # Confusion Matrix
                    cm = confusion_matrix(st.session_state.y_test, result['predictions'])
                    fig, ax = plt.subplots(figsize=(6, 4))
                    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', ax=ax)
                    ax.set_title(f'Confusion Matrix - {model_name}')
                    ax.set_xlabel('Predicted')
                    ax.set_ylabel('Actual')
                    st.pyplot(fig)
        
        else:
            st.info("👆 Train the models first to see performance metrics.")
    
    with tab3:
        st.header("Account Analysis by Username")
        
        if st.session_state.models_trained:
            # Account name input
            st.subheader("🔍 Enter Account Details")
            account_name = st.text_input("Account Username", placeholder="e.g., john_doe123")
            
            if account_name:
                st.subheader(f"Analyzing: @{account_name}")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    profile_pic = st.selectbox("Has Profile Picture", [0, 1], format_func=lambda x: "No" if x == 0 else "Yes")
                    fullname_words = st.slider("Words in Full Name", 1, 10, 3)
                    description_length = st.slider("Description Length", 0, 300, 100)
                    external_URL = st.selectbox("Has External URL", [0, 1], format_func=lambda x: "No" if x == 0 else "Yes")
                    private = st.selectbox("Private Account", [0, 1], format_func=lambda x: "No" if x == 0 else "Yes")
                    posts = st.slider("Number of Posts", 0, 1000, 50)
                
                with col2:
                    followers = st.slider("Number of Followers", 0, 5000, 200)
                    follows = st.slider("Number of Following", 0, 5000, 300)
                    
                    # Auto-calculate based on username
                    nums_in_username = sum(c.isdigit() for c in account_name)
                    st.info(f"Numbers in username: {nums_in_username}")
                    
                    # Auto-calculate full name similarity (simplified)
                    name_username = 1 if any(word.lower() in account_name.lower() for word in account_name.split('_')) else 0
                    st.info(f"Name-Username similarity: {'High' if name_username else 'Low'}")
                
                # Calculate derived features
                nums_length_username = nums_in_username
                nums_length_fullname = 2  # Default assumption
                follower_following_ratio = followers / (follows + 1)
                
                # Model selection
                selected_model = st.selectbox("Select Model", list(st.session_state.detector.models.keys()))
                
                if st.button("🔍 Analyze Account", key="predict_button"):
                    features = [
                        profile_pic, nums_length_username, fullname_words, nums_length_fullname,
                        name_username, description_length, external_URL, private,
                        posts, followers, follows, follower_following_ratio
                    ]
                    
                    prediction, probability = st.session_state.detector.predict_single(features, selected_model)
                    
                    # Results section
                    st.markdown("---")
                    st.subheader(f"📊 Analysis Results for @{account_name}")
                    
                    col1, col2 = st.columns([1, 1])
                    
                    with col1:
                        if prediction == 0:
                            st.success("✅ **REAL ACCOUNT**")
                            st.balloons()
                        else:
                            st.error("❌ **FAKE ACCOUNT**")
                            
                        if probability is not None:
                            real_prob = probability[0] * 100
                            fake_prob = probability[1] * 100
                            st.write(f"**Confidence Scores:**")
                            st.write(f"• Real: {real_prob:.1f}%")
                            st.write(f"• Fake: {fake_prob:.1f}%")
                    
                    with col2:
                        # Probability gauge
                        if probability is not None:
                            fig = go.Figure(go.Indicator(
                                mode = "gauge+number",
                                value = fake_prob,
                                domain = {'x': [0, 1], 'y': [0, 1]},
                                title = {'text': "Fake Probability %"},
                                gauge = {
                                    'axis': {'range': [None, 100]},
                                    'bar': {'color': "darkred"},
                                    'steps': [
                                        {'range': [0, 30], 'color': "lightgreen"},
                                        {'range': [30, 70], 'color': "yellow"},
                                        {'range': [70, 100], 'color': "red"}
                                    ]
                                }
                            ))
                            fig.update_layout(height=300)
                            st.plotly_chart(fig, use_container_width=True)
                    
                    # Detailed reasons
                    st.subheader("🔍 Detailed Analysis Reasons")
                    
                    reasons = []
                    risk_factors = []
                    positive_factors = []
                    
                    # Analyze each feature
                    if profile_pic == 0:
                        risk_factors.append("❌ No profile picture (common in fake accounts)")
                    else:
                        positive_factors.append("✅ Has profile picture")
                    
                    if nums_length_username > 5:
                        risk_factors.append(f"❌ Username has many numbers ({nums_length_username}) - suspicious pattern")
                    elif nums_length_username > 0:
                        reasons.append(f"⚠️ Username contains {nums_length_username} numbers")
                    else:
                        positive_factors.append("✅ Username has no numbers")
                    
                    if fullname_words < 2:
                        risk_factors.append("❌ Very short full name (less than 2 words)")
                    else:
                        positive_factors.append(f"✅ Full name has {fullname_words} words")
                    
                    if name_username == 0:
                        risk_factors.append("❌ Name and username are very different")
                    else:
                        positive_factors.append("✅ Name and username are similar")
                    
                    if description_length < 20:
                        risk_factors.append(f"❌ Very short bio ({description_length} characters)")
                    elif description_length > 100:
                        positive_factors.append(f"✅ Detailed bio ({description_length} characters)")
                    
                    if external_URL == 0:
                        reasons.append("⚠️ No external URL in bio")
                    else:
                        positive_factors.append("✅ Has external URL")
                    
                    if private == 1:
                        risk_factors.append("❌ Private account (often used by fake accounts)")
                    else:
                        positive_factors.append("✅ Public account")
                    
                    if posts < 10:
                        risk_factors.append(f"❌ Very few posts ({posts}) - inactive account")
                    elif posts > 100:
                        positive_factors.append(f"✅ Active account with {posts} posts")
                    
                    if follower_following_ratio < 0.1:
                        risk_factors.append(f"❌ Poor follower ratio ({followers}/{follows}) - follows too many")
                    elif follower_following_ratio > 0.5:
                        positive_factors.append(f"✅ Good follower ratio ({followers}/{follows})")
                    
                    if followers < 50:
                        risk_factors.append(f"❌ Very few followers ({followers})")
                    elif followers > 500:
                        positive_factors.append(f"✅ Good follower count ({followers})")
                    
                    # Display reasons
                    if risk_factors:
                        st.markdown("**🚨 Risk Factors:**")
                        for factor in risk_factors:
                            st.markdown(f"• {factor}")
                    
                    if positive_factors:
                        st.markdown("**✅ Positive Indicators:**")
                        for factor in positive_factors:
                            st.markdown(f"• {factor}")
                    
                    if reasons:
                        st.markdown("**ℹ️ Additional Notes:**")
                        for reason in reasons:
                            st.markdown(f"• {reason}")
                    
                    # Overall assessment
                    st.markdown("---")
                    risk_score = len(risk_factors)
                    positive_score = len(positive_factors)
                    
                    if risk_score > positive_score:
                        st.error(f"**⚠️ High Risk Account**: {risk_score} risk factors vs {positive_score} positive indicators")
                    elif positive_score > risk_score:
                        st.success(f"**✅ Low Risk Account**: {positive_score} positive indicators vs {risk_score} risk factors")
                    else:
                        st.warning(f"**🤔 Uncertain**: Equal risk ({risk_score}) and positive ({positive_score}) factors")
            
            else:
                st.info("👆 Enter an account username to start analysis")
        
        else:
            st.info("👆 Train the models first to analyze accounts.")
    
    with tab4:
        st.header("Feature Importance Analysis")
        
        if st.session_state.models_trained:
            # Feature importance for Random Forest
            rf_model = st.session_state.detector.trained_models['Random Forest']
            feature_importance = rf_model.feature_importances_
            feature_names = st.session_state.detector.feature_names
            
            # Create feature importance plot
            importance_df = pd.DataFrame({
                'Feature': feature_names,
                'Importance': feature_importance
            }).sort_values('Importance', ascending=True)
            
            fig = px.bar(importance_df, x='Importance', y='Feature', orientation='h',
                        title="Feature Importance (Random Forest)", color='Importance',
                        color_continuous_scale='viridis')
            st.plotly_chart(fig, use_container_width=True)
            
            # Feature descriptions
            st.subheader("Feature Descriptions")
            feature_descriptions = {
                'profile_pic': 'Whether the account has a profile picture (1) or not (0)',
                'nums_length_username': 'Number of numeric characters in the username',
                'fullname_words': 'Number of words in the full name',
                'nums_length_fullname': 'Number of numeric characters in the full name',
                'name_username': 'Similarity between name and username (1: similar, 0: different)',
                'description_length': 'Length of the account description/bio',
                'external_URL': 'Whether the account has an external URL (1) or not (0)',
                'private': 'Whether the account is private (1) or public (0)',
                'posts': 'Number of posts made by the account',
                'followers': 'Number of followers',
                'follows': 'Number of accounts being followed',
                'follower_following_ratio': 'Ratio of followers to following count'
            }
            
            for feature, description in feature_descriptions.items():
                st.write(f"**{feature}**: {description}")
        
        else:
            st.info("👆 Train the models first to see feature analysis.")

if __name__ == "__main__":
    main()