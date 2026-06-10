from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponseRedirect, JsonResponse
from django.views.decorators.http import require_POST
from django.contrib import messages
from .models import Produit, Avis, StatistiqueSite, Panier, ArticlePanier, Commande, LigneCommande
import json
from urllib.parse import urlencode

def index(request):
    """Vue de la page d'accueil"""
    produits = Produit.objects.filter(est_disponible=True)
    avis = Avis.objects.filter(est_publie=True)[:3]  # 3 derniers avis

    # Récupérer les statistiques (premier objet ou créer par défaut)
    try:
        stats = StatistiqueSite.objects.first()
    except StatistiqueSite.DoesNotExist:
        stats = StatistiqueSite.objects.create()

    context = {
        'produits': produits,
        'avis': avis,
        'stats': stats,
    }
    return render(request, 'boutique/index.html', context)


def produits_list(request):
    """Liste de tous les produits"""
    produits = Produit.objects.filter(est_disponible=True)
    categorie = request.GET.get('categorie')
    
    if categorie:
        produits = produits.filter(categorie=categorie)
    
    categories = Produit.CATEGORIE_CHOICES
    context = {
        'produits': produits,
        'categories': categories,
        'categorie_selectionnee': categorie,
    }
    return render(request, 'boutique/produits.html', context)


def produit_detail(request, produit_id):
    """Détail d'un produit"""
    produit = get_object_or_404(Produit, id=produit_id, est_disponible=True)
    context = {'produit': produit}
    return render(request, 'boutique/produit_detail.html', context)


def get_or_create_panier(request):
    """Récupérer ou créer le panier pour l'utilisateur"""
    if request.user.is_authenticated:
        email = request.user.email
    else:
        email = request.session.get('panier_email')

    if not email:
        if not request.session.session_key:
            request.session.save()
        email = f"guest_{request.session.session_key}@whatsapp.local"
        request.session['panier_email'] = email

    panier, created = Panier.objects.get_or_create(email=email)
    return panier


@require_POST
def ajouter_au_panier(request):
    """Ajouter un produit au panier (AJAX)"""
    try:
        data = json.loads(request.body)
        produit_id = data.get('produit_id')
        quantite = int(data.get('quantite', 1))
        
        produit = get_object_or_404(Produit, id=produit_id, est_disponible=True)
        
        email = data.get('email') or request.POST.get('email') or request.session.get('panier_email')
        if not email:
            if not request.session.session_key:
                request.session.save()
            email = f"guest_{request.session.session_key}@whatsapp.local"
        
        request.session['panier_email'] = email
        
        # Créer ou récupérer le panier
        panier, _ = Panier.objects.get_or_create(email=email)
        
        # Ajouter l'article
        article, created = ArticlePanier.objects.get_or_create(
            panier=panier,
            produit=produit,
            defaults={'quantite': quantite}
        )
        if not created:
            article.quantite += quantite
            article.save()
        
        return JsonResponse({
            'success': True,
            'message': f'{produit.nom} ajouté au panier',
            'total_articles': panier.articles.count(),
            'total_prix': panier.total
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)


def voir_panier(request):
    """Afficher le panier"""
    email = request.session.get('panier_email')
    panier = None
    
    if email:
        panier = Panier.objects.filter(email=email).first()
    
    context = {'panier': panier}
    return render(request, 'boutique/panier.html', context)


@require_POST
def retirer_du_panier(request, article_id):
    """Retirer un article du panier"""
    article = get_object_or_404(ArticlePanier, id=article_id)
    article.delete()
    messages.success(request, 'Article retiré du panier')
    return redirect('panier')


@require_POST
def mettre_a_jour_panier(request, article_id):
    """Mettre à jour la quantité d'un article"""
    try:
        article = get_object_or_404(ArticlePanier, id=article_id)
        quantite = int(request.POST.get('quantite', 1))
        
        if quantite > 0:
            article.quantite = quantite
            article.save()
            messages.success(request, 'Panier mis à jour')
        else:
            article.delete()
        
        return redirect('panier')
    except Exception as e:
        messages.error(request, f'Erreur: {str(e)}')
        return redirect('panier')


def commander(request):
    """Créer une commande WhatsApp à partir du panier"""
    email = request.session.get('panier_email')
    panier = None
    
    if email:
        panier = Panier.objects.filter(email=email).first()
    
    if not panier or panier.articles.count() == 0:
        messages.error(request, 'Votre panier est vide')
        return redirect('panier')
    
    if request.method == 'POST':
        nom_client = request.POST.get('nom_client')
        telephone = request.POST.get('telephone')
        adresse = request.POST.get('adresse')
        ville = request.POST.get('ville')

        if not nom_client or not telephone or not adresse or not ville:
            messages.error(request, 'Veuillez remplir tous les champs obligatoires.')
        else:
            from django.conf import settings
            whatsapp_num = getattr(settings, 'WHATSAPP_NUMBER', '2250707049711')
            article_lines = []
            for article in panier.articles.all():
                article_lines.append(f"- {article.produit.nom} x{article.quantite} : {article.sous_total} FCFA")
            article_text = '\n'.join(article_lines)
            message = (
                f"Bonjour, je souhaite passer une commande via WhatsApp.\n"
                f"Nom : {nom_client}\n"
                f"Téléphone : {telephone}\n"
                f"Adresse : {adresse}, {ville}\n"
                f"\nDétails de la commande :\n{article_text}\n\n"
                f"Total : {panier.total} FCFA\n"
                f"Merci."
            )
            url = f"https://wa.me/{whatsapp_num}?text={urlencode({'text': message})[5:]}"
            return HttpResponseRedirect(url)
    
    context = {'panier': panier}
    return render(request, 'boutique/commander.html', context)


def confirmation_commande(request, commande_id):
    """Afficher la confirmation de la commande"""
    commande = get_object_or_404(Commande, id=commande_id)
    context = {'commande': commande}
    return render(request, 'boutique/confirmation_commande.html', context)


def whatsapp_redirect(request, produit_id):
    """Redirection vers WhatsApp avec message personnalisé"""
    produit = get_object_or_404(Produit, id=produit_id, est_disponible=True)

    # Construire l'URL WhatsApp
    from django.conf import settings
    numero = getattr(settings, 'WHATSAPP_NUMBER', '2250707049711')
    message = produit.message_whatsapp_personnalise
    url = f"https://wa.me/{numero}?text={urlencode({'text': message})[5:]}"

    return HttpResponseRedirect(url)
