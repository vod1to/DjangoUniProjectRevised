from django import forms
from .models import Comment, Album, Song


class CommentForm(forms.ModelForm):
    display_name = forms.CharField(max_length=50)
    message = forms.Textarea()

    class Meta:
        model = Comment
        fields = ['message']

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('userProfile', None)
        super(CommentForm, self).__init__(*args, **kwargs)
        if user:
            self.fields['display_name'] = forms.CharField(
                max_length=101,
                initial=user.display_name,
                widget=forms.TextInput(attrs={'readonly': True})
            )

    def save(self, commit=True):
        comment = super().save(commit=False)
        comment.Commenter = f"{self.cleaned_data['display_name']}"

        if commit:
            comment.save()

        return comment


class AlbumForm(forms.ModelForm):

    class Meta:
        model = Album
        fields = ['cover', 'title', 'description',
                  'artist', 'price', 'format', 'releaseDate']


class addSongForm(forms.ModelForm):
    class Meta:
        model = Song
        fields = ['Title', 'Runtime']

    def __init__(self, *args, **kwargs):
        album_instance = kwargs.pop('album_instance', None)
        super().__init__(*args, **kwargs)
        self.album_instance = album_instance

    def save(self, commit=True):
        song_instance = super().save(commit=False)
        song_instance.save()

        if self.album_instance:
            song_instance.albums.add(self.album_instance)
        if commit:
            song_instance.save()

        return song_instance


class removeSongForm(forms.Form):
    numbers = forms.IntegerField(
        label='Input song id that you would like to remove')


class RecommendForm(forms.Form):
    recipient_email = forms.EmailField(label='Recipient Email')
