from .forms import RecommendForm
from .models import Album
from django.conf import settings
from django.core.mail import send_mail
from django.shortcuts import render, redirect
from django.utils.translation import gettext
from django.shortcuts import render, get_object_or_404, redirect
from .models import Album, Song, Comment, UserProfile
from app_album_viewer.forms import CommentForm, AlbumForm, addSongForm, removeSongForm
from django.contrib import messages
# Create your views here.

# View all albums


def allAlbums(request):
    """
    Retrieves all albums from the database and renders the 'album.html' template.

    Args:
        request (HttpRequest): The incoming HTTP request.

    Returns:
        HttpResponse: The rendered HTML response.
    """
    album_list = Album.objects.all()
    return render(request, 'album.html', {'albumList': album_list})


# View details of a album

def viewDetails(request, slug=None, pk=0):
    """
    Retrieves an album by its primary key (pk), retrieves related information, and renders the 'albumDetails.html' template.

    Args:
        request (HttpRequest): The incoming HTTP request.
        slug (str, optional): The album slug (unused in this implementation). Defaults to None.
        pk (int): The primary key of the album to retrieve. Defaults to 0.

    Returns:
        HttpResponse: The rendered HTML response.
    """

    # Get the album based on the provided primary key (pk)
    album = Album.objects.get(id=pk)

    # Count the number of songs associated with this album
    songs_count = Song.objects.filter(albums=album).count()

    # Get comments associated with this album
    comments = Comment.objects.filter(albums=album)

    # Try to retrieve the user profile for the logged-in user
    try:
        user = request.user
        user_id = user.id
        user_profile = UserProfile.objects.get(user_id__exact=user_id)
    except UserProfile.DoesNotExist:
        # If user profile doesn't exist, just render the details without the profile
        return render(request, 'albumDetails.html', {'album': album, 'songs_count': songs_count, 'comments': comments})

    # Handle POST request for submitting comments
    if request.method == "POST":
        # Create form instance with submitted data
        form = CommentForm(request.POST)
        if form.is_valid():
            # Save form data but don't commit yet
            comment = form.save(commit=False)
            comment.albums = album  # Set the album for the comment
            comment.save()  # Now save the comment with the album association
            messages.success(request, "Comment posted!")
            # Redirect back to details page
            return redirect('details', pk=pk, slug=slug)
        else:
            new_form = CommentForm()  # Create a new blank form for re-submission
            messages.error(request, 'invalid comment, try again')
            # Display specific error messages for each field using `new_form.errors` dictionary
            for field, errors in new_form.errors.items():
                for error in errors:
                    messages.error(request, f"Error in {field}: {error}")
            return render(request, 'albumDetails.html', {'album': album, 'songs_count': songs_count, 'comments': comments, 'form': new_form, 'userProfile': user_profile})

    # Handle GET request (or any non-POST request)
    else:
        # Pre-populate the comment form with the retrieved user profile
        form = CommentForm(userProfile=user_profile)
        return render(request, 'albumDetails.html', {'album': album, 'songs_count': songs_count, 'comments': comments, 'form': form, 'userProfile': user_profile})


def EditView(request):
    """
    Renders the edit view for superusers, displaying a list of all albums.

    Args:
        request (HttpRequest): The incoming HTTP request.

    Returns:
        HttpResponse: The rendered HTML response or a redirect.
    """

    if request.user.is_superuser:
        album_list = Album.objects.all()
        return render(request, 'editView.html', {'albumList': album_list})
    else:
        messages.error(
            request, "You have to be an admin to edit the album viewer")
        return redirect('viewAll')


def deleteAlbum(request, slug=None, pk=0):
    """
    Deletes an album if the user is a superuser.

    Args:
        request (HttpRequest): The incoming HTTP request.
        slug (str, optional): The album slug (unused in this implementation). Defaults to None.
        pk (int): The primary key of the album to delete. Defaults to 0.

    Returns:
        HttpResponse: The rendered HTML response or a redirect.
    """

    if request.user.is_superuser:
        album = get_object_or_404(Album, id=pk)
        album.delete()
        messages.success(request, 'deletion complete')
        return redirect('editView')
    else:
        messages.error(
            request, "You have to be an admin to edit the album viewer")
        return redirect('viewAll')


# create function for album model

def addAlbum(request):
    """
    Handles adding a new album and renders the 'addAlbum.html' template.

    Args:
        request (HttpRequest): The incoming HTTP request.

    Returns:
        HttpResponse: The rendered HTML response or a redirect.
    """

    if request.user.is_superuser:
        # Only allow superusers to access the add album view
        if request.method == "POST":
            # Handle POST request for submitting the album form
            # Create form with data and uploaded files
            form = AlbumForm(request.POST, request.FILES)
            if form.is_valid():
                form.save()  # Save the new album data
                messages.success(request, "album added")
                # Redirect back to edit view after successful addition
                return redirect('editView')
            else:
                # Handle form validation errors
                for field, errors in form.errors.items():
                    for error in errors:
                        messages.error(request, f'Error in {field}: {error}')
                # General error message
                messages.error(request, 'invalid instance, try again')
                # Render form with errors
                return render(request, "addAlbum.html", {'form': form})
        else:
            # Handle GET request (or any non-POST request)
            form = AlbumForm()  # Create a blank form
            # Render the form for adding album
            return render(request, "addAlbum.html", {'form': form})
    else:
        # Restrict access for non-superuser users
        messages.error(
            request, "You have to be an admin to edit the album viewer")
        return redirect('viewAll')


# Update function for album model

def editAlbum(request, slug=None, pk=0):
    """
    Handles editing an album and renders the 'editAlbum.html' template.

    Args:
        request (HttpRequest): The incoming HTTP request.
        slug (str, optional): The album slug (unused in this implementation). Defaults to None.
        pk (int): The primary key of the album to edit. Defaults to 0.

    Returns:
        HttpResponse: The rendered HTML response or a redirect.
    """

    if request.user.is_superuser:
        # Only allow superusers to access the edit album view
        # Retrieve album by primary key
        album = get_object_or_404(Album, id=pk)

        if request.method == "POST":
            # Handle POST request for submitting the edited album form
            # Pre-populate with existing data
            form = AlbumForm(request.POST, request.FILES, instance=album)
            if form.is_valid():
                form.save()  # Save the edited album data
                messages.success(request, 'album edited')
                # Redirect back to edit view after successful edit
                return redirect('editView')
            else:
                # Handle form validation errors
                # Create a new form with existing data for re-editing
                new_form = AlbumForm(instance=album)
                specific_error_message = "Please check the length of the text field or the cover file. Allowed types are png, jpeg and jpg"
                messages.error(request, 'invalid edit, try again')
                # Specific message for potential issues
                messages.error(request, specific_error_message)
                for field, errors in form.errors.items():
                    for error in errors:
                        messages.error(request, f'Error in {field}: {error}')
                # Render form with errors
                return render(request, 'editAlbum.html', {'form': new_form})
        else:
            # Handle GET request (or any non-POST request)
            # Create a form pre-populated with existing album data
            form = AlbumForm(instance=album)
            # Render the form for editing the album
            return render(request, "editAlbum.html", {'form': form})
    else:
        # Restrict access for non-superuser users
        messages.error(
            request, "You have to be an admin to edit the album viewer")
        return redirect('viewAll')

def Recommend(request, slug=None, pk=0):
    """
    Handles recommending an album and renders the 'Recommend.html' template.

    Args:
        request (HttpRequest): The incoming HTTP request.
        slug (str, optional): The album slug. Defaults to None.
        pk (int): The primary key of the album. Defaults to 0.

    Returns:
        HttpResponse: The rendered HTML response or a redirect.
    """

    # Restrict superusers from recommending
    if request.user.is_superuser:
        messages.error(request, gettext("Superusers can't recommend"))
        return redirect('viewAll')

    # Validate album information
    if slug is None or pk is None:
        messages.error(request, gettext(
            "Invalid album, try again from an album detailed page"))
        return redirect('viewAll')

    # Retrieve the album based on slug
    album = get_object_or_404(Album, slug=slug)

    # Try to retrieve user profile for personalized message
    try:
        user = request.user
        id = user.id
        userProfile = UserProfile.objects.get(user_id__exact=id)
        body = gettext("RecommendEmailMessageWithUser") % {
            'user': userProfile.display_name, 'album': album.title}
    except UserProfile.DoesNotExist:
        # Use generic message if user profile doesn't exist
        body = gettext("RecommendEmailMessage") % {'album': album.title}

    # Handle POST request for submitting recommendation email
    if request.method == 'POST':
        form = RecommendForm(request.POST)
        if form.is_valid():
            recipient_email = form.cleaned_data['recipient_email']
            subject = gettext("RecommendEmailSubject")
            try:
                send_mail(subject, body, settings.EMAIL_HOST_USER,
                          [recipient_email])
                # Success message and redirect
                messages.success(request, "Recommendation sent successfully")
                return redirect('viewAll')
            except Exception as e:
                # Error message with details and redirect back to recommend form
                messages.error(request, f"Error sending email: {e}")
                return redirect('reccomend', pk=album.pk, slug=album.slug)
        else:
            # Handle invalid form data and redirect back to recommend form
            messages.error(request, "Invalid form data")
            return redirect('reccomend', pk=album.pk, slug=album.slug)

    # Handle GET request (or any non-POST request)
    else:
        form = RecommendForm()
        return render(request, 'Recommend.html', {'album': album, 'form': form})


def trackList(request, pk=0):
    """
    Displays the track list for a given album.

    Args:
        request (HttpRequest): The incoming HTTP request.
        pk (int): The primary key of the album.

    Returns:
        HttpResponse: The rendered HTML response.
    """

    # Retrieve the album by its primary key
    album = get_object_or_404(Album, id=pk)
    # Get all songs associated with the album
    songs = Song.objects.filter(albums=album)

    return render(request, 'trackList.html', {'album': album, 'songs': songs})


def editTracklist(request, slug=None, pk=0):
    """
    Handles editing the tracklist of an album and renders the 'editTrack.html' template.

    Args:
        request (HttpRequest): The incoming HTTP request.
        slug (str, optional): The album slug (unused in this implementation). Defaults to None.
        pk (int): The primary key of the album to edit. Defaults to 0.

    Returns:
        HttpResponse: The rendered HTML response or a redirect.
    """
    if request.user.is_superuser:
        album = get_object_or_404(Album, id=pk)
        # form for info of the song
        addForm = addSongForm(album_instance=album)
        # form for the key of the song that admin would like to remove
        songs = Song.objects.filter(albums=album)
        removeForm = removeSongForm()
        if request.method == "POST":
            addForm = addSongForm(album_instance=album,
                                  data=request.POST or None)
            removeForm = removeSongForm(request.POST or None)
            if addForm is not None:  # Check if the admin wants to remove or add
                if addForm.is_valid():
                    addForm.save()
                    messages.success(request, 'Song added')
                    return redirect('editTrack', slug=slug, pk=pk)
            if removeForm is not None:  # Check if the admin wants to remove or add
                if removeForm.is_valid():
                    key = removeForm.cleaned_data.get('numbers')
                    try:
                        song_instance = Song.objects.get(id=key)
                    except:
                        messages.error(request, 'No such song exists')
                        return redirect('editTrack', slug=slug, pk=pk)
                    if song_instance not in songs:
                        messages.error(
                            request, 'Key provided does not exist in this album')
                        return redirect('editTrack', slug=slug, pk=pk)
                    else:
                        song_instance.delete()
                        messages.success(request, 'Song deleted')
                        return redirect('editTrack', slug=slug, pk=pk)
                else:
                    messages.error(
                        request, 'Cant add the song due to validation errors, try again')
                    for field, errors in addForm.errors.items():
                        for error in errors:
                            messages.error(request, f"Error in {
                                           field}:{error}")
                    return render(request, 'editTrack.html', {'addForm': addForm, 'removeForm': removeForm, 'songs': songs})
        else:
            return render(request, 'editTrack.html', {'addForm': addForm, 'removeForm': removeForm, 'songs': songs})
    else:
        messages.error(
            request, "You have to be an admin to edit the album viewer")
        return redirect('viewAll')
