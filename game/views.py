"""
Views for the Falling & Catch game.
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .game_config import GAME_MODES, GAME_LEVELS, get_game_config, ANIMALS_DATA, SHAPES_DATA
from .models import GameElement, GameAsset
import json
import uuid


def _get_asset_url(asset_key):
    """Get the URL for an uploaded game asset, or None if not set."""
    try:
        asset = GameAsset.objects.get(asset_key=asset_key)
        return asset.image.url
    except GameAsset.DoesNotExist:
        return None


def home_view(request):
    """Landing page for the game."""
    context = {
        'mascot_url': _get_asset_url('mascot'),
    }
    return render(request, 'game/home.html', context)


def level_select_view(request):
    """Mode and level selection screen."""
    context = {
        'modes': GAME_MODES,
        'levels': GAME_LEVELS,
    }
    return render(request, 'game/level_select.html', context)


def calibration_view(request):
    """Hand tracking calibration screen."""
    return render(request, 'game/calibration.html')


def play_view(request, mode, level):
    """Main game screen."""
    try:
        config = get_game_config(mode, level)
        
        # Inject uploaded image URLs into the config
        if mode == 'alphabet':
            uploaded = GameElement.objects.filter(mode='alphabet')
            image_map = {elem.key: elem.image.url for elem in uploaded}
            if image_map:
                config['mode']['image_map'] = image_map
        
        elif mode in ('animals', 'shapes'):
            uploaded = GameElement.objects.filter(mode=mode)
            
            for elem in uploaded:
                if elem.is_custom:
                    if config['mode'].get('data') is None:
                        config['mode']['data'] = {}
                    
                    config['mode']['data'][elem.key] = {
                        'name': elem.name,
                        'riddle': elem.riddle or f'the {elem.name.lower()}',
                        'image_url': elem.image.url,
                    }
                    
                    if elem.key not in config['mode'].get('items', []):
                        config['mode']['items'].append(elem.key)
                    if elem.key not in config['mode'].get('correct_items', []):
                        config['mode']['correct_items'].append(elem.key)
                else:
                    if config['mode'].get('data') and elem.key in config['mode']['data']:
                        config['mode']['data'][elem.key]['image_url'] = elem.image.url
        
        # Get basket asset URL
        basket_url = _get_asset_url('basket')
        
        context = {
            'mode': mode,
            'level': level,
            'config_json': json.dumps(config),
            'mode_name': config['mode']['name'],
            'level_name': config['level']['name'],
            'basket_url': basket_url or '',
        }
        
        return render(request, 'game/play.html', context)
    
    except ValueError as e:
        return render(request, 'game/level_select.html', {
            'error': str(e),
            'modes': GAME_MODES,
            'levels': GAME_LEVELS,
        })


ALPHABET_LETTERS = list('ABCDEFGHIJKLMNOPQRSTUVWXYZ')


def admin_panel_view(request):
    """Developer admin panel for managing game element images."""
    uploaded = {(e.mode, e.key): e for e in GameElement.objects.all()}
    
    # ── Game Assets ───────────────────────────────────
    assets = {}
    for asset in GameAsset.objects.all():
        assets[asset.asset_key] = {
            'pk': asset.pk,
            'image_url': asset.image.url,
            'label': asset.label,
        }
    
    asset_slots = [
        {
            'key': 'mascot',
            'title': 'Splash Screen Mascot',
            'desc': 'The robot head on the home screen. Upload a custom image to replace it.',
            'default_emoji': '🤖',
            'size_hint': '120×120px',
            'has_image': 'mascot' in assets,
            'image_url': assets['mascot']['image_url'] if 'mascot' in assets else None,
            'element_pk': assets['mascot']['pk'] if 'mascot' in assets else None,
        },
        {
            'key': 'basket',
            'title': 'Game Basket',
            'desc': 'The catch basket during gameplay. Upload a custom image to replace it.',
            'default_emoji': '🧺',
            'size_hint': '100×80px',
            'has_image': 'basket' in assets,
            'image_url': assets['basket']['image_url'] if 'basket' in assets else None,
            'element_pk': assets['basket']['pk'] if 'basket' in assets else None,
        },
    ]
    
    # ── Alphabet ──────────────────────────────────────
    alphabet_list = []
    for letter in ALPHABET_LETTERS:
        elem = uploaded.get(('alphabet', letter))
        alphabet_list.append({
            'key': letter,
            'name': letter,
            'has_image': elem is not None,
            'image_url': elem.image.url if elem else None,
            'element_pk': elem.pk if elem else None,
            'is_custom': False,
        })
    
    # ── Animals ───────────────────────────────────────
    animals_list = []
    for key, data in ANIMALS_DATA.items():
        elem = uploaded.get(('animals', key))
        animals_list.append({
            'key': key,
            'name': data['name'],
            'has_image': elem is not None,
            'image_url': elem.image.url if elem else None,
            'element_pk': elem.pk if elem else None,
            'is_custom': False,
        })
    
    custom_animals = GameElement.objects.filter(mode='animals', is_custom=True)
    for elem in custom_animals:
        existing_keys = {a['key'] for a in animals_list}
        if elem.key not in existing_keys:
            animals_list.append({
                'key': elem.key,
                'name': elem.name,
                'has_image': True,
                'image_url': elem.image.url,
                'element_pk': elem.pk,
                'is_custom': True,
                'riddle': elem.riddle,
            })
    
    # ── Shapes ────────────────────────────────────────
    shapes_list = []
    for key, data in SHAPES_DATA.items():
        elem = uploaded.get(('shapes', key))
        shapes_list.append({
            'key': key,
            'name': data['name'],
            'has_image': elem is not None,
            'image_url': elem.image.url if elem else None,
            'element_pk': elem.pk if elem else None,
            'is_custom': False,
        })
    
    custom_shapes = GameElement.objects.filter(mode='shapes', is_custom=True)
    for elem in custom_shapes:
        existing_keys = {s['key'] for s in shapes_list}
        if elem.key not in existing_keys:
            shapes_list.append({
                'key': elem.key,
                'name': elem.name,
                'has_image': True,
                'image_url': elem.image.url,
                'element_pk': elem.pk,
                'is_custom': True,
                'riddle': elem.riddle,
            })
    
    context = {
        'asset_slots': asset_slots,
        'alphabet': alphabet_list,
        'animals': animals_list,
        'shapes': shapes_list,
        'image_size': 80,
    }
    return render(request, 'game/admin.html', context)


@require_POST
def upload_element_image(request):
    """Handle image upload for a game element (existing or new custom)."""
    mode = request.POST.get('mode')
    key = request.POST.get('key')
    name = request.POST.get('name')
    image = request.FILES.get('image')
    riddle = request.POST.get('riddle', '')
    is_custom = request.POST.get('is_custom') == 'true'
    
    if not all([mode, name, image]):
        return redirect('game:admin_panel')
    
    if is_custom and not key:
        key = f'custom_{uuid.uuid4().hex[:6]}'
    
    if not key:
        return redirect('game:admin_panel')
    
    elem, created = GameElement.objects.update_or_create(
        mode=mode,
        key=key,
        defaults={
            'name': name,
            'image': image,
            'riddle': riddle,
            'is_custom': is_custom,
        }
    )
    
    return redirect('game:admin_panel')


@require_POST
def upload_asset_image(request):
    """Handle image upload for a global game asset (mascot, basket)."""
    asset_key = request.POST.get('asset_key')
    label = request.POST.get('label', '')
    image = request.FILES.get('image')
    
    if not all([asset_key, image]):
        return redirect('game:admin_panel')
    
    asset, created = GameAsset.objects.update_or_create(
        asset_key=asset_key,
        defaults={
            'label': label or asset_key,
            'image': image,
        }
    )
    
    return redirect('game:admin_panel')


@require_POST
def delete_element_image(request, pk):
    """Delete an uploaded game element image."""
    elem = get_object_or_404(GameElement, pk=pk)
    if elem.image:
        elem.image.delete(save=False)
    elem.delete()
    return redirect('game:admin_panel')


@require_POST
def delete_asset_image(request, pk):
    """Delete an uploaded game asset image."""
    asset = get_object_or_404(GameAsset, pk=pk)
    if asset.image:
        asset.image.delete(save=False)
    asset.delete()
    return redirect('game:admin_panel')
