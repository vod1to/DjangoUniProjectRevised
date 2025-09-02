import os
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, Client
from django.contrib.auth.models import User, AnonymousUser
from django.urls import reverse
from app_album_viewer.models import UserProfile, Comment, Album
from django.utils import timezone


class appPageViewsTest(TestCase):
    def test_show_home_view(self):
        response = self.client.get(reverse('show_home'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'home.html')

    def test_show_help_view(self):
        response = self.client.get(reverse('show_help'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'help.html')

    def test_show_about_view(self):
        response = self.client.get(reverse('show_about'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'about.html')

    def test_show_contact_view(self):
        response = self.client.get(reverse('show_contact'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'contact.html')


class RegistrationTest(TestCase):

    def setUp(self):
        self.client = Client()

    def test_successful_registration(self):
        # Valid data
        data = {
            'username': 'test_user',
            'email': 'test@example.com',
            'password1': 'password123',
            'password2': 'password123',
            'first_name': 'Test',
            'last_name': 'User',
        }

        # Submit POST request
        response = self.client.post(reverse('signup'), data)

        # Check for successful registration and redirect
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse('login'))

        # Check that user is created
        user = User.objects.get(username=data['username'])
        self.assertEqual(user.email, data['email'])

        # Check that profile is created
        profile = user.userprofile  # Assuming UserProfile model linked through ForeignKey
        self.assertEqual(profile.first_name, data['first_name'])
        self.assertEqual(profile.last_name, data['last_name'])

        # Check for success message
        messages = list(response.context['messages'])
        self.assertEqual(len(messages), 1)
        self.assertEqual(
            str(messages[0]), 'Registration successful. You can now log in.')

    def test_invalid_registration(self):
        # Missing password confirmation
        data = {
            'username': 'test_user',
            'email': 'test@example.com',
            'password1': 'password123',
        }

        # Submit POST request with invalid data
        response = self.client.post(reverse('signup'), data)

        # Check for rendering the signup form again
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'registration/signup.html')

        # Check for error messages in context
        self.assertTrue(response.context['form'].errors)
        # Assuming UserProfileForm exists
        self.assertTrue(response.context['form2'].errors)

        # Check for error message
        messages = list(response.context['messages'])
        self.assertEqual(len(messages), 1)
        self.assertTrue(messages[0].level_tag == 'ERROR')


class AccountAnonymousViewTest(TestCase):
    def test_anonymous_user_access(self):
        # Set request user to AnonymousUser (not logged in)
        self.user = AnonymousUser()
        # Simulate the view with the request object
        response = self.client.get(reverse('show_account'))

        # Check for redirect to login page
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse('login'))




class AccountViewTest(TestCase):

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='test_user', password='password')
        self.profile = UserProfile.objects.create(
            user=self.user, display_name="Test User")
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

        Comment.objects.create(
            Commenter=self.profile.display_name, message="Test comment", albums = self.album)

    def test_successful_access(self):
        # Login the user
        self.client.login(username='test_user', password='password')

        # Send GET request to show_account
        response = self.client.get(reverse('show_account'))

        # Check for successful rendering
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'accountView.html')

        # Check context data
        self.assertEqual(response.context['profile'], self.profile)
        comments = response.context['comments']
        self.assertEqual(len(comments), 1)  # One test comment
        self.assertEqual(comments[0].message, "Test comment")

