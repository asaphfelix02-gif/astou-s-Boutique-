from django.contrib import admin
from .models import Produit, Avis, StatistiqueSite, Commande, LigneCommande, Panier, ArticlePanier

admin.site.site_header = "Administration Astou_Shop"
admin.site.site_title = "Astou_Shop"
admin.site.index_title = "Tableau de bord 2026"


@admin.register(Produit)
class ProduitAdmin(admin.ModelAdmin):
    list_display = ['nom', 'categorie', 'prix', 'est_disponible', 'ordre', 'date_ajout']
    list_editable = ['prix', 'est_disponible', 'ordre']
    list_filter = ['categorie', 'est_disponible', 'date_ajout']
    search_fields = ['nom', 'description']
    ordering = ['ordre', '-date_ajout']
    readonly_fields = ['date_ajout']
    fieldsets = (
        ('Produit', {
            'fields': ('nom', 'categorie', 'prix', 'description', 'image')
        }),
        ('Vente', {
            'fields': ('est_disponible', 'message_whatsapp_personnalise', 'ordre')
        }),
        ('Date', {
            'fields': ('date_ajout',),
            'classes': ('collapse',)
        }),
    )

@admin.register(Avis)
class AvisAdmin(admin.ModelAdmin):
    list_display = ['nom_client', 'ville', 'note', 'est_publie', 'date_creation']
    list_editable = ['est_publie']
    list_filter = ['note', 'est_publie', 'date_creation']
    search_fields = ['nom_client', 'ville']
    readonly_fields = ['date_creation']

@admin.register(StatistiqueSite)
class StatistiqueSiteAdmin(admin.ModelAdmin):
    list_display = ['nombre_clients_satisfaits', 'taux_satisfaction', 'temps_reponse_moyenne']


class LigneCommandeInline(admin.TabularInline):
    model = LigneCommande
    extra = 1
    readonly_fields = ['sous_total']


@admin.register(Commande)
class CommandeAdmin(admin.ModelAdmin):
    list_display = ['id', 'nom_client', 'telephone', 'ville', 'total', 'statut', 'date_creation']
    list_editable = ['statut']
    list_filter = ['statut', 'date_creation']
    search_fields = ['nom_client', 'email', 'telephone']
    readonly_fields = ['date_creation', 'date_modification']
    inlines = [LigneCommandeInline]
    date_hierarchy = 'date_creation'
    fieldsets = (
        ('Informations client', {
            'fields': ('nom_client', 'email', 'telephone', 'adresse', 'ville')
        }),
        ('Commande', {
            'fields': ('total', 'statut', 'notes')
        }),
        ('Dates', {
            'fields': ('date_creation', 'date_modification'),
            'classes': ('collapse',)
        }),
    )


class ArticlePanierInline(admin.TabularInline):
    model = ArticlePanier
    extra = 1
    readonly_fields = ['sous_total']


@admin.register(Panier)
class PanierAdmin(admin.ModelAdmin):
    list_display = ['email', 'total', 'date_modification']
    list_filter = ['date_creation', 'date_modification']
    search_fields = ['email']
    readonly_fields = ['date_creation', 'date_modification']
    inlines = [ArticlePanierInline]
