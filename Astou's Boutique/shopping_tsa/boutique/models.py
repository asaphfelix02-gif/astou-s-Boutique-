from django.db import models

class Produit(models.Model):
    CATEGORIE_CHOICES = [
        ('BIRTHDAY', 'Anniversaire'),
        ('POLAROID', 'Photos Polaroid'),
        ('ACCESSOIRES', 'Accessoires'),
        ('AUTRE', 'Autre'),
    ]

    nom = models.CharField(max_length=200)
    categorie = models.CharField(max_length=20, choices=CATEGORIE_CHOICES)
    prix = models.IntegerField(help_text="Prix en FCFA")
    description = models.TextField()
    image = models.ImageField(upload_to='produits/', blank=True, null=True)
    est_disponible = models.BooleanField(default=True)
    message_whatsapp_personnalise = models.TextField(help_text="Message à envoyer sur WhatsApp")
    ordre = models.IntegerField(default=0, help_text="Ordre d'affichage")
    date_ajout = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['ordre', '-date_ajout']

    def __str__(self):
        return self.nom

class Avis(models.Model):
    nom_client = models.CharField(max_length=100)
    ville = models.CharField(max_length=100, default="Abidjan")
    note = models.IntegerField(choices=[(i, i) for i in range(1, 6)])
    commentaire = models.TextField()
    est_publie = models.BooleanField(default=True)
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date_creation']

    def __str__(self):
        return f"{self.nom_client} - {self.note} étoiles"

class StatistiqueSite(models.Model):
    nombre_clients_satisfaits = models.IntegerField(default=120)
    taux_satisfaction = models.IntegerField(default=98, help_text="En pourcentage")
    temps_reponse_moyenne = models.IntegerField(default=15, help_text="En minutes")

    class Meta:
        verbose_name = "Statistique du site"
        verbose_name_plural = "Statistiques du site"

    def __str__(self):
        return "Statistiques du site"


class Commande(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'En attente'),
        ('CONFIRMED', 'Confirmée'),
        ('SHIPPED', 'Expédiée'),
        ('DELIVERED', 'Livrée'),
        ('CANCELLED', 'Annulée'),
    ]

    nom_client = models.CharField(max_length=100)
    email = models.EmailField()
    telephone = models.CharField(max_length=20)
    adresse = models.CharField(max_length=300)
    ville = models.CharField(max_length=100)
    total = models.IntegerField(help_text="Total en FCFA")
    statut = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    notes = models.TextField(blank=True)
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-date_creation']

    def __str__(self):
        return f"Commande #{self.id} - {self.nom_client}"


class LigneCommande(models.Model):
    commande = models.ForeignKey(Commande, on_delete=models.CASCADE, related_name='articles')
    produit = models.ForeignKey(Produit, on_delete=models.SET_NULL, null=True)
    quantite = models.IntegerField(default=1)
    prix_unitaire = models.IntegerField(help_text="Prix en FCFA au moment de la commande")

    def __str__(self):
        return f"{self.quantite}x {self.produit.nom if self.produit else 'Produit supprimé'}"

    @property
    def sous_total(self):
        return self.quantite * self.prix_unitaire


class Panier(models.Model):
    email = models.EmailField(unique=True)
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Panier"
        verbose_name_plural = "Paniers"

    def __str__(self):
        return f"Panier de {self.email}"

    @property
    def total(self):
        return sum(item.sous_total for item in self.articles.all())


class ArticlePanier(models.Model):
    panier = models.ForeignKey(Panier, on_delete=models.CASCADE, related_name='articles')
    produit = models.ForeignKey(Produit, on_delete=models.CASCADE)
    quantite = models.IntegerField(default=1)

    class Meta:
        unique_together = ['panier', 'produit']

    def __str__(self):
        return f"{self.quantite}x {self.produit.nom}"

    @property
    def sous_total(self):
        return self.quantite * self.produit.prix
