# Cloud Storage Setup for Spotify Clone

## Option 1: Cloudinary (Recommended for Beginners)

### Step 1: Sign Up
1. Go to https://cloudinary.com/users/register_free
2. Create a free account
3. Get your credentials from the dashboard

### Step 2: Install Package
```bash
pip install cloudinary django-cloudinary-storage
```

### Step 3: Update settings.py
```python
INSTALLED_APPS = [
    # ... other apps
    'cloudinary_storage',
    'cloudinary',
]

# Cloudinary Configuration
import cloudinary
cloudinary.config(
    cloud_name = "your_cloud_name",
    api_key = "your_api_key",
    api_secret = "your_api_secret"
)

# Use Cloudinary for media files
DEFAULT_FILE_STORAGE = 'cloudinary_storage.storage.MediaCloudinaryStorage'
```

### Step 4: Update .env
```
CLOUDINARY_CLOUD_NAME=your_cloud_name
CLOUDINARY_API_KEY=your_api_key
CLOUDINARY_API_SECRET=your_api_secret
```

### Step 5: Upload Files
Your existing Django file upload will automatically use Cloudinary!

---

## Option 2: AWS S3 (Most Scalable)

### Step 1: Create AWS Account
1. Go to https://aws.amazon.com/s3/
2. Create an S3 bucket
3. Get your access keys

### Step 2: Install Package
```bash
pip install django-storages boto3
```

### Step 3: Update settings.py
```python
INSTALLED_APPS = [
    # ... other apps
    'storages',
]

# AWS S3 Configuration
AWS_ACCESS_KEY_ID = os.getenv('AWS_ACCESS_KEY_ID')
AWS_SECRET_ACCESS_KEY = os.getenv('AWS_SECRET_ACCESS_KEY')
AWS_STORAGE_BUCKET_NAME = 'your-bucket-name'
AWS_S3_REGION_NAME = 'us-east-1'  # Change to your region
AWS_S3_FILE_OVERWRITE = False
AWS_DEFAULT_ACL = None

# Use S3 for media files
DEFAULT_FILE_STORAGE = 'storages.backends.s3boto3.S3Boto3Storage'
```

### Step 4: Update .env
```
AWS_ACCESS_KEY_ID=your_access_key
AWS_SECRET_ACCESS_KEY=your_secret_key
AWS_STORAGE_BUCKET_NAME=your-bucket-name
```

---

## Option 3: Backblaze B2 (Most Affordable)

### Step 1: Create Account
1. Go to https://www.backblaze.com/b2/sign-up.html
2. Create a bucket
3. Get your application keys

### Step 2: Install Package
```bash
pip install django-storages b2sdk
```

### Step 3: Update settings.py
```python
INSTALLED_APPS = [
    # ... other apps
    'storages',
]

# Backblaze B2 Configuration
AWS_ACCESS_KEY_ID = os.getenv('B2_APPLICATION_KEY_ID')
AWS_SECRET_ACCESS_KEY = os.getenv('B2_APPLICATION_KEY')
AWS_STORAGE_BUCKET_NAME = 'your-bucket-name'
AWS_S3_ENDPOINT_URL = 'https://s3.us-west-001.backblazeb2.com'  # Your endpoint
AWS_S3_REGION_NAME = 'us-west-001'

DEFAULT_FILE_STORAGE = 'storages.backends.s3boto3.S3Boto3Storage'
```

---

## YouTube Download to Cloud

For downloading YouTube videos and uploading to cloud storage:

```python
import yt_dlp
import cloudinary.uploader

def download_and_upload_youtube(url):
    # Download to temporary location
    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': '/tmp/%(title)s.%(ext)s',
    }
    
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        filename = ydl.prepare_filename(info)
    
    # Upload to Cloudinary
    result = cloudinary.uploader.upload(
        filename,
        resource_type="video",
        folder="music"
    )
    
    return result['secure_url']
```

---

## Pricing Comparison

| Service | Free Tier | Storage Cost | Bandwidth Cost |
|---------|-----------|--------------|----------------|
| Cloudinary | 10GB storage, 25GB bandwidth | $0.10/GB | $0.12/GB |
| AWS S3 | 5GB for 12 months | $0.023/GB | $0.09/GB |
| Backblaze B2 | 10GB storage | $0.005/GB | Free (1GB/day) |

**Recommendation**: Start with **Cloudinary** for simplicity, then migrate to **Backblaze B2** if you need to scale affordably.
