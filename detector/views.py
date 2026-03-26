from django.shortcuts import render, redirect
from django.core.files.storage import FileSystemStorage
from django.http import StreamingHttpResponse
from django.conf import settings

from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout

import cv2
import os
import time

from .detect import detect_objects
from .video_detect import process_video
from .webcam_stream import generate_frames


# 🔐 LOGIN VIEW
def login_view(request):

    if request.method == "POST":

        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect("home")
        else:
            return render(request, "login.html", {"error": "Invalid credentials"})

    return render(request, "login.html")


# 📝 SIGNUP VIEW (PROFESSIONAL)
def signup_view(request):

    if request.method == "POST":

        full_name = request.POST.get("full_name")
        username = request.POST.get("username")
        email = request.POST.get("email")
        age = request.POST.get("age")
        gender = request.POST.get("gender")
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")

        # Password match check
        if password != confirm_password:
            return render(request, "signup.html", {"error": "Passwords do not match"})

        # Username exists check
        if User.objects.filter(username=username).exists():
            return render(request, "signup.html", {"error": "Username already exists"})

        # Create user
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        # Save full name
        user.first_name = full_name
        user.save()

        return render(request, "signup.html", {"success": "Account created successfully!"})

    return render(request, "signup.html")


# 🔁 FORGOT PASSWORD (simple version)
def forgot_password(request):

    if request.method == "POST":

        username = request.POST.get("username")
        new_password = request.POST.get("password")

        try:
            user = User.objects.get(username=username)
            user.set_password(new_password)
            user.save()
            return redirect("login")

        except User.DoesNotExist:
            return render(request, "forgot_password.html", {"error": "User not found"})

    return render(request, "forgot_password.html")


# 🏠 HOME VIEW
def home(request):

    context = {}

    # Webcam
    if request.GET.get("webcam"):
        context["webcam"] = True
        return render(request, "home.html", context)

    # Upload
    if request.method == "POST" and request.FILES.get('file'):

        file = request.FILES['file']
        fs = FileSystemStorage()

        filename = fs.save(file.name, file)
        file_path = fs.path(filename)

        # 🎥 VIDEO
        if filename.lower().endswith(('.mp4', '.avi', '.mov', '.mkv')):

            output_video = process_video(file_path)

            context = {
                "preview_video": filename,
                "output_video": output_video,
                "time": time.time()
            }

        # 🖼 IMAGE
        else:

            output_image, objects = detect_objects(file_path)

            context = {
                "preview_image": filename,
                "output_image": output_image,
                "objects": objects
            }

    return render(request, "home.html", context)


# 🎥 WEBCAM STREAM
def webcam_stream(request):
    return StreamingHttpResponse(
        generate_frames(),
        content_type='multipart/x-mixed-replace; boundary=frame'
    )


# 📸 CAPTURE IMAGE
def capture_image(request):

    cap = cv2.VideoCapture(0)
    ret, frame = cap.read()
    cap.release()

    context = {}

    if ret:

        filename = "captured_image.jpg"
        filepath = os.path.join(settings.MEDIA_ROOT, filename)

        cv2.imwrite(filepath, frame)

        output_image, objects = detect_objects(filepath)

        context = {
            "output_image": output_image,
            "objects": objects
        }

    return render(request, "home.html", context)


# 🔓 LOGOUT
def logout_view(request):
    logout(request)
    return redirect("login")