from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect

from blog.forms import PhotoForm
from blog.models import Photo


# Create your views here.
@login_required
def home(request):
    photos = Photo.objects.all()
    return render(request, 'blog/home.html', {'photos': photos})


@login_required
def photo_upload(request):
    form = PhotoForm()

    if request.method == 'POST':
        form = PhotoForm(request.POST, request.FILES)
        if form.is_valid():
            photo = form.save(commit=False)
            photo.uploader = request.user
            photo.save()
            return redirect('home')

    return render(request, 'blog/photo_upload.html', {'form': form})
