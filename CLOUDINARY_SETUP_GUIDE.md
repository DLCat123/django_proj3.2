# Cloudinary Setup Instructions

## Step 1: Get Your Credentials

1. Go to https://cloudinary.com/users/register_free
2. Sign up with GitHub, Google, or Email
3. After logging in, you'll see your **Dashboard**
4. Copy these three values:
   - **Cloud Name**
   - **API Key**
   - **API Secret**

## Step 2: Add Credentials to .env

Open your `.env` file and add:

```
CLOUDINARY_CLOUD_NAME=your_cloud_name_here
CLOUDINARY_API_KEY=your_api_key_here
CLOUDINARY_API_SECRET=your_api_secret_here
```

Replace the values with your actual credentials from the Cloudinary dashboard.

## Step 3: Enable Cloudinary Storage

In `projretr3_2/settings.py`, find this line (around line 159):

```python
# DEFAULT_FILE_STORAGE = 'cloudinary_storage.storage.MediaCloudinaryStorage'
```

**Uncomment it** (remove the `#`) to enable cloud storage:

```python
DEFAULT_FILE_STORAGE = 'cloudinary_storage.storage.MediaCloudinaryStorage'
```

## Step 4: Test It!

Now when you upload files through your Django app, they'll automatically go to Cloudinary!

### Test with existing forms:
1. Go to http://127.0.0.1:8000/create/
2. Upload a song with an audio file
3. The file will be stored on Cloudinary instead of locally!

### Check your uploads:
- Go to https://cloudinary.com/console/media_library
- You'll see all your uploaded files there

## Step 5: Update YouTube Download Script (Optional)

If you want to download YouTube videos and upload them to Cloudinary, use this updated script:

```python
import yt_dlp
import cloudinary.uploader
import os

def download_youtube_to_cloudinary(url):
    # Download to temporary location
    temp_path = '/tmp/youtube_download'
    os.makedirs(temp_path, exist_ok=True)
    
    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': f'{temp_path}/%(title)s.%(ext)s',
    }
    
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        filename = ydl.prepare_filename(info)
        title = info.get('title', 'Unknown')
    
    # Upload to Cloudinary
    result = cloudinary.uploader.upload(
        filename,
        resource_type="video",
        folder="music",
        public_id=title
    )
    
    # Delete local file
    os.remove(filename)
    
    print(f"Uploaded to Cloudinary: {result['secure_url']}")
    return result['secure_url']

# Example usage
if __name__ == "__main__":
    url = 'https://www.youtube.com/watch?v=WNmsURkR2-w'
    cloudinary_url = download_youtube_to_cloudinary(url)
    print(f"File URL: {cloudinary_url}")
```

## Benefits

✅ **No local storage needed** - Files go straight to the cloud
✅ **Access from anywhere** - Your files are available globally
✅ **Free tier** - 10GB storage + 25GB bandwidth/month
✅ **Automatic optimization** - Cloudinary optimizes your media files
✅ **Easy to use** - Works with your existing Django forms

## Troubleshooting

If uploads aren't working:
1. Check that your `.env` credentials are correct
2. Make sure you uncommented the `DEFAULT_FILE_STORAGE` line
3. Restart your Django server: `python manage.py runserver`
