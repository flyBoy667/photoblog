from django.db import models
from django.conf import settings
from PIL import Image


# Create your models here.


class Photo(models.Model):
    image = models.ImageField()
    caption = models.CharField(max_length=128, blank=True, verbose_name='Légende')
    uploader = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    date_created = models.DateTimeField(auto_now_add=True)

    IMAGE_MAX_SIZE = (800, 800)

    def resize_image(self):
        image = Image.open(self.image)
        image.thumbnail(self.IMAGE_MAX_SIZE)
        # sauvegarde de l’image redimensionnée dans le système de fichiers
        # ce n’est pas la méthode save() du modèle !
        image.save(self.image.path)

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        self.resize_image()


class Blog(models.Model):
    photo = models.ForeignKey(Photo, null=True, on_delete=models.SET_NULL, blank=True)
    title = models.CharField(max_length=128, verbose_name='Titre')
    content = models.CharField(max_length=5000, verbose_name='Contenu')
    # author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True)
    contributors = models.ManyToManyField(settings.AUTH_USER_MODEL, through='BlogContributor',
                                          related_name='contributions')
    date_created = models.DateTimeField(auto_now_add=True)
    starred = models.BooleanField(default=False)
    word_count = models.IntegerField(null=True, blank=True)

    class Meta:
        # Permission personalise
        permissions = [
            ('change_blog_title', "Peut changer le titre d'un billet")
        ]

    def _get_word_count(self):
        return len(self.content.split(' '))

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        self.word_count = self._get_word_count()


class BlogContributor(models.Model):
    contributor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    blog = models.ForeignKey(Blog, on_delete=models.CASCADE)
    contribution = models.CharField(max_length=255, blank=True)

    # Nous avons défini l’attribut unique_together dans la classe Meta pour garantir qu’il n’y a qu’une seule
    # instance de BlogContributor pour chaque paire contributor-blog.
    class Meta:
        unique_together = ('blog', 'contribution')
