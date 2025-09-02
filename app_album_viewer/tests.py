from django.contrib.auth.models import User
from django.test import TestCase, Client
from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils import timezone
from .models import UserProfile, Album, Song, Comment
from django.contrib.auth.models import User, AnonymousUser
from django.core.validators import MinValueValidator
from django.core.exceptions import ValidationError
from PIL import Image
from django.contrib.messages import get_messages
import os
from django.urls import reverse
from .forms import CommentForm, addSongForm, removeSongForm, AlbumForm
image_path = os.path.join('media', 'album_covers', 'default.jpg')


class AlbumModelTest(TestCase):
    def setUp(self):
        # Create a user for testing UserProfile
        self.user = User.objects.create_user(
            username='testuser', password='testpassword')
        self.user_profile = UserProfile.objects.create(
            user=self.user, display_name='TestUser')
        with open(image_path, 'rb') as imageFile:
            image = SimpleUploadedFile('default.jpg', imageFile.read())
        # Create an album for testing Album
        self.album = Album.objects.create(
            cover=image,
            title='Test Album',
            description='Test Description',
            artist='Test Artist',
            price=20.00,
            format=Album.MediaFormat.CD,
            releaseDate=timezone.now().date(),
            slug='test-album'
        )

    def test_album_slug(self):
        # Test that the slug is created correctly
        self.assertEqual(self.album.slug, 'test-album')

    def test_album_price_validation(self):
        # Test that album price cannot be below 0
        with self.assertRaises(ValidationError):
            self.album.price = -5.00
            self.album.full_clean()

    def test_album_release_date_validation(self):
        # Test that release date cannot be too far into the future
        with self.assertRaises(ValidationError):
            self.album.releaseDate = timezone.now().date() + timezone.timedelta(days=365 *
                3) + timezone.timedelta(days=1)
            self.album.full_clean()


class SongModelTest(TestCase):

    def setUp(self):
        # Create a user for testing UserProfile
        self.user = User.objects.create_user(
            username='testuser', password='testpassword')
        self.user_profile = UserProfile.objects.create(
            user=self.user, display_name='TestUser')
        with open(image_path, 'rb') as imageFile:
            image = SimpleUploadedFile('default.jpg', imageFile.read())
        # Create an album for testing Album
        self.album = Album.objects.create(
            cover=image,
            title='Test Album',
            description='Test Description',
            artist='Test Artist',
            price=20.00,
            format=Album.MediaFormat.CD,
            releaseDate=timezone.now().date(),
            slug='test-album'
        )

        # Create a song for testing Song
        self.song = Song.objects.create(Title='Test Song', Runtime=180)
        self.song.albums.add(self.album)

    def test_song_runtime_validation(self):
        # Test that song runtime must be a positive integer
        with self.assertRaises(ValidationError):
            self.song.Runtime = 0
            self.song.full_clean()


class CommentModelTest(TestCase):

    def setUp(self):
        # Create a user for testing UserProfile
        self.user = User.objects.create_user(
            username='testuser', password='testpassword')
        self.user_profile = UserProfile.objects.create(
            user=self.user, display_name='TestUser')
        with open(image_path, 'rb') as imageFile:
            image = SimpleUploadedFile('default.jpg', imageFile.read())
        # Create an album for testing Album
        self.album = Album.objects.create(
            cover=image,
            title='Test Album',
            description='Test Description',
            artist='Test Artist',
            price=20.00,
            format=Album.MediaFormat.CD,
            releaseDate=timezone.now().date(),
            slug='test-album'
        )

        # Create a comment for testing Comment
        self.comment = Comment.objects.create(
            message='Test Comment', Commenter='TestUser', albums=self.album)

    def test_comment_album_relation(self):
        # Test that the comment is related to the correct album
        self.assertEqual(self.comment.albums, self.album)


class UserProfileModelTest(TestCase):
    def test_user_profile_with_valid_display_name(self):
        # Create a user for testing UserProfile
        user = User.objects.create_user(
            username='testuser', password='testpassword',
            email='sample@gmail.com', first_name='John', last_name='Doe')
        # Create an instance of UserProfile with a valid display_name
        profile = UserProfile(user=user, display_name='ValidName')
        profile.full_clean()  # This should not raise a ValidationError

        # Save the instance to the database
        profile.save()

        # Retrieve the instance from the database and assert the display_name
        retrieved_profile = UserProfile.objects.get(pk=profile.pk)
        self.assertEqual(retrieved_profile.display_name, 'ValidName')

    def test_user_profile_with_invalid_display_name(self):
        # Create a user for testing UserProfile
        user = User.objects.create_user(
            username='testuser2', password='testpassword',
            email='sample@gmail.com', first_name='John', last_name='Doe')

        # Create an instance of UserProfile with an invalid display_name
        profile = UserProfile(user=user, display_name='')

        # This should raise a ValidationError because the display_name is empty
        with self.assertRaises(ValidationError):
            profile.full_clean()
        
        profile = UserProfile(user = user, display_name = "TwentyLengthCheck1111")

        with self.assertRaises(ValidationError):
            profile.full_clean()


class appAlbumViewerViewsTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser', password='testpassword',
            email='sample@gmail.com', first_name='John', last_name='Doe')
        image_path = 'media/album_covers/default.jpg'
        self.user_profile = UserProfile.objects.create(
            user=self.user, display_name='TestDisplayName')
        with open(image_path, 'rb') as imageFile:
            image = SimpleUploadedFile('default.jpg', imageFile.read())
        self.album = Album.objects.create(
            cover=image,
            title='Test Album',
            description='Test Description',
            artist='Test Artist',
            price=20.00,
            format=Album.MediaFormat.CD,
            releaseDate=timezone.now().date(),
            slug='test-album'
        )
        self.song1 = Song.objects.create(
            Title='Song 1', Runtime=1)
        self.song2 = Song.objects.create(
            Title='Song 2', Runtime=2)
        self.song1.albums.set([self.album])
        self.song2.albums.set([self.album])

    def test_AllAlbumView(self):
        response = self.client.get(reverse('viewAll'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'album.html')

    def test_trackListView(self):
        response = self.client.get(reverse('songsList', args=[self.album.pk])) 
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'trackList.html')
    
    def test_recommendView(self):
        response = self.client.get(reverse('reccomend', args=(self.album.pk,self.album.slug)))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response,'Recommend.html')


    def test_edit_view_for_non_superuser(self):
        user = User.objects.create_user('user', 'user@example.com', 'password')
        self.client.force_login(user)
        response = self.client.get(reverse('editView'))
        self.assertRedirects(response, reverse('viewAll'))

class EditPagesViewsTest(TestCase):
    def test_all_albums_view(self):
        response = self.client.get(reverse('viewAll'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'album.html')
    
    def test_viewDetails_view(self):
        with open(os.path.join('media', 'album_covers', 'default.jpg'), 'rb') as imageFile:
            image = SimpleUploadedFile('default.jpg', imageFile.read())
        self.album = Album.objects.create(
            cover=image,
            title='Test Album',
            description='Test Description',
            artist='Test Artist',
            price=20.00,
            format=Album.MediaFormat.CD,
            releaseDate=timezone.now().date(),
            slug='test-album'
        )
        response = self.client.get(reverse('details', args=(self.album.pk, self.album.slug,)))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'albumDetails.html')

    def editView_nonsuper_user_Test(self):
        self.user = AnonymousUser
        response = self.client.get(reverse('editView'))
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, 'album.html')

        self.user = User.objects.create_user('user', 'user@example.com', 'password')
        self.client.force_login(self.user)
        response = self.client.get(reverse('editView'))
        self.assertEqual(response.status_code, 302)
        self.assertTemplateUsed(response, 'album.html')
    
    def editView_superuser_Test(self):
        self.user = User.objects.create_superuser('admin', 'admin@example.com', 'password')
        self.client.force_login(self.user)
        response = self.client.get(reverse('editView'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'album.html')


class DeleteAlbumTest(TestCase):
    def setUp(self):
        with open(os.path.join('media', 'album_covers', 'default.jpg'), 'rb') as imageFile:
            image = SimpleUploadedFile('default.jpg', imageFile.read())
        self.client = Client()
        self.super_user = User.objects.create_user(
            username='superuser', password='password123', is_superuser=True)
        self.album = Album.objects.create(
            cover=image,
            title='Test Album',
            description='Test Description',
            artist='Test Artist',
            price=20.00,
            format=Album.MediaFormat.CD,
            releaseDate=timezone.now().date(),
            slug='test-album'
        )

    def test_delete_album_by_non_superuser(self):
        # Create a non-superuser
        self.client.login(username='notsuperuser',
                          password='notsuperuserpassword')
        response = self.client.post(
            reverse('deleteAlbum', args=(self.album.pk, self.album.slug,)))

        # Check for redirect to view all page
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse('viewAll'))
        messages = get_messages(response.request)
        found_message = False
        for message in messages:
            if message.message == "You have to be an admin to edit the album viewer":
                found_message = True
                break
        self.assertTrue(found_message)

    def test_delete_album_by_superuser(self):
        self.client.login(username='superuser', password='password123')
        response = self.client.post(
            reverse('deleteAlbum', args=(self.album.pk, self.album.slug,)))

        # Check for successful redirect
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse('editView'))

        # Check if album is deleted
        messages = get_messages(response.request)
        self.assertFalse(Album.objects.filter(pk=self.album.pk).exists())
        messages = get_messages(response.request)
        found_message = False
        for message in messages:
            if message.message == "deletion complete":
                found_message = True
                break
        self.assertTrue(found_message)


class AddAlbumTest(TestCase):

    def setUp(self):
        self.client = Client()
        self.super_user = User.objects.create_user(
            username='superuser', password='password123', is_superuser=True)


    def test_add_album_by_superuser_valid_data(self):
        with open(os.path.join('media', 'album_covers', 'default.jpg'), 'rb') as imageFile:
            image = SimpleUploadedFile('default.jpg', imageFile.read())
        self.client.login(username='superuser', password='password123')
        data = {'cover': image , 
                'title': 'New Album',
                  'description' : 'test description',
                  'artist': 'Test Artist',
                  'price' : 5.00,
                  'format' : Album.MediaFormat.CD,
                  'releaseDate' : '2022-01-01',
                  }
        response = self.client.post(
            reverse('addAlbum'), data=data, follow=True)  # follow for redirect

        # Check for successful redirect
        self.assertEqual(response.status_code, 302)
        self.assertTemplateUsed(response, 'editView.html')
        # Check if album is created
        self.assertTrue(Album.objects.filter(title='New Album').exists())

    def test_add_album_by_superuser_invalid_data(self):
        self.client.login(username='superuser', password='password123')
        data = {'title': ''}  # Missing required title field
        response = self.client.post(reverse('addAlbum'), data=data)

        # Check for rendering the addAlbum form again
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'addAlbum.html')
        # Check for form errors
        self.assertTrue(response.context['form'].errors)

    def test_add_album_by_non_superuser(self):
        # Create a non-superuser
        self.client.login(username='notsuperuser',
                          password='notsuperuserpassword')
        response = self.client.post(reverse('addAlbum'))

        # Check for redirect to view all page
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse('viewAll'))


class EditAlbumTest(TestCase):

    def setUp(self):
        self.client = Client()
        self.super_user = User.objects.create_user(
            username='superuser', password='password123', is_superuser=True)
        with open(os.path.join('media', 'album_covers', 'default.jpg'), 'rb') as imageFile:
            image = SimpleUploadedFile('default.jpg', imageFile.read())
        self.album = Album.objects.create(
            cover=image,
            title='Test Album',
            description='Test Description',
            artist='Test Artist',
            price=20.00,
            format=Album.MediaFormat.CD,
            releaseDate=timezone.now().date(),
            slug='test-album'
        )

    def test_edit_album_by_superuser_valid_data(self):
        self.client.login(username='superuser', password='password123')
        data = {'title': 'Updated Album Title', 'artist': 'Updated Artist'}
        response = self.client.post(
            reverse('editAlbum', args=(self.album.pk, self.album.slug,)), data=data)

        # Check for successful render
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response,'editView.html')


        # Check if album is updated
        updated_album = Album.objects.get(pk=self.album.pk)
        self.assertEqual(updated_album.title, 'Updated Album Title')
        self.assertEqual(updated_album.artist, 'Updated Artist')

    def test_edit_album_by_superuser_invalid_data(self):
        self.client.login(username='superuser', password='password123')
        data = {'title': ''}  # Missing required title field
        response = self.client.post(
            reverse('editAlbum', args=(self.album.pk, self.album.slug,)), data=data)

        # Check for rendering the editAlbum form again
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'editAlbum.html')

    def test_edit_album_by_non_superuser(self):
        # Create a non-superuser
        self.client.login(username='notsuperuser',
                          password='notsuperuserpassword')
        response = self.client.post(
            reverse('editAlbum', args=(self.album.pk, self.album.slug,)))

        # Check for redirect to view all page
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse('viewAll'))\
    
class tracklistEditTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.super_user = User.objects.create_user(
            username='superuser', password='password123', is_superuser=True)
        with open(os.path.join('media', 'album_covers', 'default.jpg'), 'rb') as imageFile:
            image = SimpleUploadedFile('default.jpg', imageFile.read())
        self.album = Album.objects.create(
            cover=image,
            title='Test Album',
            description='Test Description',
            artist='Test Artist',
            price=20.00,
            format=Album.MediaFormat.CD,
            releaseDate=timezone.now().date(),
            slug='test-album'
        )
        self.song = Song.objects.create(
            Title='Test Song',
            Runtime=120)
        self.song.albums.set([self.album])

    def test_edit_tracklist_by_superuser_add_song(self):
        self.client.login(username='superuser', password='password123')
        data = {'title': 'New Song', 'track_number': 2}
        response = self.client.post(
            reverse('editTrack',  args=(self.album.pk, self.album.slug,)), data=data)

        # Check for successful redirect
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse(
            'editTrack', args=(self.album.pk, self.album.slug,)))

        # Check if new song is added
        new_song = Song.objects.get(title='New Song')
        self.assertEqual(new_song.album, self.album)
        self.assertEqual(new_song.track_number, 2)
    def test_edit_tracklist_by_superuser_remove_song(self):
        self.client.login(username='superuser', password='password123')
        data = {'numbers': self.song.pk}  # Send song ID for removal
        response = self.client.post(
            reverse('editTrack', args=(self.album.pk, self.album.slug,)), data=data)

        # Check for successful redirect
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse(
            'editTrack',  args=(self.album.pk, self.album.slug,)))
        
        # Check if song is removed
        self.assertRaises(Song.DoesNotExist,
                        lambda: Song.objects.get(pk=self.song.pk))
        
    def test_edit_tracklist_by_superuser_invalid_add_data(self):
        self.client.login(username='superuser', password='password123')
        data = {'track_number': 2}  # Missing required title field
        response = self.client.post(
            reverse('editTrack',  args=(self.album.pk, self.album.slug,)), data=data)

        # Check for rendering the editTrack form again
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'editTrack.html')

    def test_edit_tracklist_by_superuser_remove_nonexistent_song(self):
        self.client.login(username='superuser', password='password123')
        data = {'numbers': 100}  # Invalid song ID
        response = self.client.post(
            reverse('editTrack',  args=(self.album.pk, self.album.slug,)), data=data)

        # Check for successful redirect
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse(
            'editTrack', args=(self.album.pk, self.album.slug,)))
