# Deployment Guide for AQI Neural Engine

This project is optimized for deployment on **Streamlit Cloud**.

## Steps to Deploy:

1.  **Push to GitHub:**
    Make sure all your code, including `app.py`, `src/`, `artifacts/`, and `requirements.txt`, is pushed to a GitHub repository.

2.  **Streamlit Cloud:**
    - Go to [share.streamlit.io](https://share.streamlit.io/).
    - Connect your GitHub account.
    - Click **"New app"**.
    - Select your repository, branch, and set the main file path to `app.py`.

3.  **Advanced Settings:**
    - Since this project uses TensorFlow, ensure your `requirements.txt` includes `tensorflow-cpu` if you want to save space/time, though `tensorflow` usually works fine.

4.  **Launch:**
    Streamlit will automatically install dependencies and host your app. You will get a custom URL like `https://your-project-name.streamlit.app`.

## Why Deploy?
- **Accessibility:** Teachers and classmates can access the project via a simple link.
- **Presentation:** No need to setup the environment on the presentation laptop.
- **Portfolio:** Great addition to your LinkedIn or resume!
