import shutil
import tempfile
from io import BytesIO

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from PIL import Image

from .models import Service

TMP_MEDIA = tempfile.mkdtemp(prefix="mc_media_")


def make_image(name="photo.jpg", fmt="JPEG"):
    buf = BytesIO()
    Image.new("RGB", (40, 30), (200, 30, 30)).save(buf, fmt)
    return SimpleUploadedFile(name, buf.getvalue(), content_type="image/jpeg")


@override_settings(MEDIA_ROOT=TMP_MEDIA)
class ServicePhotoTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(TMP_MEDIA, ignore_errors=True)

    def setUp(self):
        self.admin = get_user_model().objects.create_superuser("root", "r@test.ua", "pass12345")
        self.client.force_login(self.admin)

    def test_admin_form_has_file_input(self):
        response = self.client.get("/admin/main/service/add/")
        self.assertContains(response, 'type="file"')
        self.assertContains(response, 'name="image"')

    def test_upload_photo_through_admin(self):
        response = self.client.post("/admin/main/service/add/", {
            "title": "Послуга з фото", "description": "опис", "price_from": "1000",
            "is_active": "on", "image": make_image(),
        })
        self.assertEqual(response.status_code, 302, response.content[:500])
        service = Service.objects.get(title="Послуга з фото")
        self.assertTrue(service.image.name.startswith("services/"))
        self.assertTrue(service.image.storage.exists(service.image.name))

    def test_admin_rejects_non_image(self):
        bad = SimpleUploadedFile("evil.jpg", b"this is not an image", content_type="image/jpeg")
        response = self.client.post("/admin/main/service/add/", {
            "title": "Погана", "description": "x", "price_from": "1", "image": bad,
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Service.objects.filter(title="Погана").exists())

    def test_service_without_photo_is_ok(self):
        response = self.client.post("/admin/main/service/add/", {
            "title": "Без фото", "description": "x", "price_from": "5"})
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Service.objects.get(title="Без фото").image)

    def test_photo_shown_in_admin_list_catalog_and_api(self):
        service = Service.objects.create(title="Aaa Фото", description="d", price_from=1)
        service.image.save("p.jpg", make_image(), save=True)
        url = service.image.url
        self.assertIn(url, self.client.get("/admin/main/service/").content.decode())
        self.assertIn(url, self.client.get("/catalog/").content.decode())
        data = self.client.get(f"/api/v1/services/{service.pk}/").json()
        self.assertTrue(data["image"].endswith(url))
        self.assertTrue(data["image"].startswith("http"))

    def test_api_image_null_without_photo(self):
        service = Service.objects.create(title="Без фото API", description="d", price_from=1)
        self.assertIsNone(self.client.get(f"/api/v1/services/{service.pk}/").json()["image"])