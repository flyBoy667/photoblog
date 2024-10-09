from itertools import chain

from django.contrib.auth.decorators import login_required, permission_required
from django.core.paginator import Paginator
from django.shortcuts import render, redirect, get_object_or_404
from django.forms import formset_factory
from django.db.models import Q
from blog import models
from blog.forms import PhotoForm, BlogForm, DeleteBlogForm, FollowUserForm


# Create your views here.
@login_required
def home(request):
    blogs = models.Blog.objects.filter(
        Q(contributors__in=request.user.follows.all()) | Q(starred=True)
    )

    photos = models.Photo.objects.filter(
        uploader__in=request.user.follows.all()
    ).exclude(
        blog__in=blogs
    )

    blogs_and_photos = sorted(
        chain(blogs, photos),
        key=lambda instance: instance.date_created,
        reverse=True
    )

    paginator = Paginator(blogs_and_photos, 2)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
    }
    return render(request, 'blog/home.html', context=context)


def photo_feed(request):
    photos = models.Photo.objects.filter(
        uploader__in=request.user.follows.all()).order_by('-date_created')

    paginator = Paginator(photos, 4)
    page_num = request.GET.get('page')
    page_obj = paginator.get_page(page_num)
    context = {
        'page_obj': page_obj,
    }
    return render(request, 'blog/photo_feed.html', context=context)


@login_required
@permission_required('blog.add_photo', raise_exception=True)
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


@permission_required(['blog.add_photo', 'blog.add_blog'], raise_exception=True)
@login_required
def blog_and_photo_upload(request):
    blog_form = BlogForm()
    photo_form = PhotoForm()

    if request.method == 'POST':
        blog_form = BlogForm(request.POST)
        photo_form = PhotoForm(request.POST, request.FILES)

        if all([blog_form.is_valid(), photo_form.is_valid()]):
            photo = photo_form.save(commit=False)
            photo.uploader = request.user
            photo.save()

            blog = blog_form.save(commit=False)
            blog.photo = photo
            blog.save()
            blog.contributors.add(request.user, through_defaults={"contribution": "Auteur Principal"})
            return redirect('home')

    context = {'blog_form': blog_form, 'photo_form': photo_form}
    return render(request, 'blog/create_blog_post.html', context=context)


@login_required
def view_blog(request, blog_id):
    blog = get_object_or_404(models.Blog, id=blog_id)
    return render(request, 'blog/view_blog.html', {'blog': blog})


@permission_required('blog.change_blog', raise_exception=True)
@login_required
def edit_blog(request, blog_id):
    blog = get_object_or_404(models.Blog, id=blog_id)
    edit_form = BlogForm(instance=blog)
    delete_form = DeleteBlogForm()
    if request.method == 'POST':
        if 'edit_blog' in request.POST:
            edit_form = BlogForm(request.POST, instance=blog)
            if edit_form.is_valid():
                edit_form.save()
                return redirect('home')
        if 'delete_blog' in request.POST:
            delete_form = DeleteBlogForm(request.POST)
            if delete_form.is_valid():
                blog.delete()
                return redirect('home')
    context = {
        'edit_form': edit_form,
        'delete_form': delete_form
    }
    return render(request, 'blog/edit_blog.html', context)


@permission_required('blog.add_photo', raise_exception=True)
@login_required
def create_multiple_photos(request):
    PhotoFormSet = formset_factory(PhotoForm, extra=5)
    formset = PhotoFormSet()

    if request.method == 'POST':
        formset = PhotoFormSet(request.POST, request.FILES)
        if formset.is_valid():
            for form in formset:
                if form.cleaned_data:
                    photo = form.save(commit=False)
                    photo.uploader = request.user
                    photo.save()
            return redirect('home')

    return render(request, 'blog/create_multiple_photos.html', {'formset': formset})


@login_required
def follow_users(request):
    form = FollowUserForm(instance=request.user)
    if request.method == 'POST':
        form = FollowUserForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            return redirect('home')

    return render(request, 'blog/follow_users_form.html', {'form': form})
