from django.test import TestCase
from django.urls import reverse
from video_collection.models import Video
from django.db import IntegrityError
from django.core.exceptions import ValidationError


class TestHomePageMessage(TestCase):
    """Home page should display the correct app title."""
    def test_app_title_messages_shown_on_home_page(self):
        url = reverse('home')
        response = self.client.get(url)
        self.assertContains(response, 'Makeup tutorial Videos')


class TestAddVideos(TestCase):
    """A valid video should be added successfully and appear on the list page."""
    def test_add_video(self):

         # Data for a valid video submission
        valid_video = {
            'name': 'Easy makeup',
            'url': 'https://www.youtube.com/watch?v=hYiZ3hMP9pE',
            'notes': 'in less than 5 minutes'
        }

        # Submit POST request to add_video
        url = reverse('add_video')
        response = self.client.post(url, data=valid_video, follow=True)

        # Successful submission should redirect to video_list
        self.assertTemplateUsed(response, 'video_collection/video_list.html')
        self.assertContains(response, 'Easy makeup') # Video name should appear on the page

        # Ensure exactly one video saved
        video_count = Video.objects.count()
        self.assertEqual(1, video_count)

        # Check that the saved video has correct fields
        video = Video.objects.first()
        self.assertEqual('Easy makeup', video.name)
        self.assertEqual('https://www.youtube.com/watch?v=hYiZ3hMP9pE', video.url)
        self.assertEqual('in less than 5 minutes', video.notes)

    def test_add_video_invalid_url_not_added(self):

        """Invalid YouTube URLs should NOT be saved and should display error messages."""
        invalid_video_urls = [
            'https://www.youtube.com/watch',
            'https://www.youtube.com/watch?',
            'https://www.youtube.com/watch?abc=123',
            'https://www.youtube.com/watch?v=',
            'https://github.com',
            'https://minneapolis.edu',
            'https://minneapolis.edu?v=123456'
        ]

        # Loop through many bad URLs to ensure validation works
        for invalid_video_url in invalid_video_urls:

            new_video = {
                'name': 'example',
                'url': invalid_video_url,
                'notes': 'example notes'
            }

            url = reverse('add_video')
            response = self.client.post(url, new_video)

            # Should stay on add page because URL is invalid
            self.assertTemplateUsed(response, 'video_collection/add.html')

             # Collect all messages displayed to user
            messages = response.context['messages']
            message_texts = [message.message for message in messages]

             # Both error messages should appear
            self.assertIn('Invalid YouTube URL', message_texts)
            self.assertIn('Please check the data entered.', message_texts)
            
            # No video should be saved
            video_count = Video.objects.count()
            self.assertEqual(0, video_count)

class TestVideoList(TestCase):
    def test_all_videos_displayed_in_correct_order(self):
        
        # Create videos intentionally out of order
        v1 = Video.objects.create(name='ZXY', notes='example', url='https://www.youtube.com/watch?v=123')
        v2 = Video.objects.create(name='abc', notes='example', url='https://www.youtube.com/watch?v=124')
        v3 = Video.objects.create(name='AAA', notes='example', url='https://www.youtube.com/watch?v=125')
        v4 = Video.objects.create(name='lmn', notes='example', url='https://www.youtube.com/watch?v=126')

        # Expected order after sorting alphabetically
        expected_video_order = [v3, v2, v4, v1]

        url = reverse('video_list')
        response = self.client.get(url)

        videos_in_template = list(response.context['videos'])

        # Ensure videos appear in correct order
        self.assertEqual(videos_in_template, expected_video_order)


    def test_no_video_message(self):
        """When no videos exist, the 'No videos' message should appear."""
        url = reverse('video_list')
        response = self.client.get(url)

        self.assertContains(response, 'No videos')
        self.assertEqual(0, len(response.context['videos']))


    def test_video_number_message_one_video(self):

        """The list page should use correct singular form for 1 video."""
        v1 = Video.objects.create(
            name='ZXY',
            notes='example',
            url='https://www.youtube.com/watch?v=123'
        )

        url = reverse('video_list')
        response = self.client.get(url)

        self.assertContains(response, '1 video') #SINGLE
        self.assertNotContains(response, '1 videos') #incorrect


    def test_video_number_message_two_videos(self):

        """The list page should pluralize correctly for 2 videos."""
        v1 = Video.objects.create(
            name='ZXY',
            notes='example',
            url='https://www.youtube.com/watch?v=123'
        )
        v2 = Video.objects.create(
            name='ZXY',
            notes='example',
            url='https://www.youtube.com/watch?v=124'
        )

        url = reverse('video_list')
        response = self.client.get(url)

        self.assertContains(response, '2 videos') #plural


class TestVideoSearch(TestCase):
    pass

class TestVideoModel(TestCase):

    def test_invalid_url_raises_validation_error(self):
         
        """Model should raise ValidationError for many types of invalid URLs."""
        invalid_video_urls = [
            'https://www.youtube.com/watch',
            'https://www.youtube.com/watch/somethingelse',
            'https://www.youtube.com/watch/somethingelse?v=1234567',
            'https://www.youtube.com/watch?',
            'https://www.youtube.com/watch?abc=123',
            'https://www.youtube.com/watch?v=',
            'https://github.com',
            '12345678',
            'https://www.youtube.com/watch',
            'https://www.youtube.com/watch/somethingelse?v=1234567',
            'https://minneapolis.edu',
            'https://minneapolis.edu?v=123456'
        ]

        for invalid_video_url in invalid_video_urls:
            with self.assertRaises(ValidationError):# Every invalid URL should trigger a ValidationError
                Video.objects.create(
                    name='example',
                    url=invalid_video_url,
                    notes='example note'
                )

        self.assertEqual(0, Video.objects.count())


    def test_duplicate_video_raises_integrity_error(self):
        """Two videos with the same video_id should not be allowed."""

        v1 = Video.objects.create(
            name='ZXY',
            notes='example',
            url='https://www.youtube.com/watch?v=123'
        )

         # Attempt to add duplicate video with same video_id=123
        with self.assertRaises(IntegrityError):
            Video.objects.create(
                name='ZXY',
                notes='example',
                url='https://www.youtube.com/watch?v=123'
            )


class TestVideoDetail(TestCase):
    """Tests for the video detail page created in Part 2."""

    def test_video_detail_page_displays_video_info(self):
        """Detail page should show all information for an existing video."""

        # Create a video to test the detail page
        video = Video.objects.create(
            name='Easy makeup',
            notes='Natural look tutorial',
            url='https://www.youtube.com/watch?v=12345'
        )

        # Build URL for this video's detail page
        url = reverse('video_detail', args=[video.id])
        response = self.client.get(url)

        # Page should load successfully
        self.assertEqual(response.status_code, 200)

        # The correct video information should be displayed
        self.assertContains(response, 'Easy makeup')
        self.assertContains(response, 'Natural look tutorial')
        self.assertContains(response, 'https://www.youtube.com/watch?v=12345')
        self.assertContains(response, video.video_id)   # video_id must appear somewhere

    def test_video_detail_returns_404_for_invalid_video(self):
        """Requesting a non-existent video ID should return a 404 error."""

        # ID 9999 does not exist
        url = reverse('video_detail', args=[9999])
        response = self.client.get(url)

        # Django should return a 404 response
        self.assertEqual(response.status_code, 404)


