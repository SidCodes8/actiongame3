from django.db import models


class GameElement(models.Model):
    """
    Stores uploaded images for game elements (animals and shapes).
    Each record maps a mode + key to an uploaded image file.
    Custom elements (is_custom=True) are user-created additions.
    """
    MODE_CHOICES = [
        ('alphabet', 'Alphabet'),
        ('animals', 'Animals'),
        ('shapes', 'Shapes'),
    ]

    mode = models.CharField(max_length=20, choices=MODE_CHOICES)
    key = models.CharField(max_length=10, help_text='Emoji key from game config (e.g. 🐶)')
    name = models.CharField(max_length=50, help_text='Display name (e.g. Dog)')
    image = models.ImageField(upload_to='game_elements/')
    riddle = models.CharField(max_length=200, blank=True, default='', help_text='Riddle/hint for this element')
    is_custom = models.BooleanField(default=False, help_text='True if this is a user-created element')
    uploaded_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('mode', 'key')
        ordering = ['mode', 'name']

    def __str__(self):
        prefix = '[Custom] ' if self.is_custom else ''
        return f"{prefix}{self.get_mode_display()} - {self.name} ({self.key})"


class GameAsset(models.Model):
    """
    Stores global game assets that can be customized via the developer panel.
    Examples: splash screen mascot, game basket image.
    """
    ASSET_CHOICES = [
        ('mascot', 'Splash Mascot'),
        ('basket', 'Game Basket'),
    ]

    asset_key = models.CharField(max_length=30, unique=True, choices=ASSET_CHOICES)
    label = models.CharField(max_length=60, help_text='Friendly display label')
    image = models.ImageField(upload_to='game_assets/')
    uploaded_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.get_asset_key_display()} - {self.label}"
