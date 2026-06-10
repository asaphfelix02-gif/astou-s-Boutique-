from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('produits/', views.produits_list, name='produits_list'),
    path('produit/<int:produit_id>/', views.produit_detail, name='produit_detail'),
    path('panier/', views.voir_panier, name='panier'),
    path('ajouter-au-panier/', views.ajouter_au_panier, name='ajouter_au_panier'),
    path('retirer-du-panier/<int:article_id>/', views.retirer_du_panier, name='retirer_du_panier'),
    path('mettre-a-jour-panier/<int:article_id>/', views.mettre_a_jour_panier, name='mettre_a_jour_panier'),
    path('commander/', views.commander, name='commander'),
    path('confirmation/<int:commande_id>/', views.confirmation_commande, name='confirmation_commande'),
    path('whatsapp/<int:produit_id>/', views.whatsapp_redirect, name='whatsapp_redirect'),
]