from django.core.management.base import BaseCommand

from api.models.category import Category
from api.models.skills import Skill


CATEGORIES = {
    "Développement web": [
        "HTML",
        "CSS",
        "JavaScript",
        "React",
        "Django",
        "Django REST Framework",
        "TypeScript",
        "Next.js",
    ],

    "Développement logiciel": [
        "Python",
        "Java",
        "C#",
        "C++",
        "PHP",
        "Node.js",
        "API REST",
        "Git",
    ],

    "Design graphique": [
        "Logo Design",
        "Identité visuelle",
        "Adobe Photoshop",
        "Adobe Illustrator",
        "Canva",
        "Design de flyers",
        "Design de brochures",
    ],

    "UI/UX Design": [
        "UI Design",
        "UX Design",
        "Figma",
        "Wireframing",
        "Prototypage",
        "Design mobile",
        "Design web",
    ],

    "Montage vidéo": [
        "Montage vidéo",
        "Adobe Premiere Pro",
        "DaVinci Resolve",
        "After Effects",
        "Shorts",
        "TikTok",
        "YouTube",
    ],

    "Animation": [
        "Animation 2D",
        "Animation 3D",
        "Motion Design",
        "Character Design",
        "Animation de logo",
        "Effets visuels",
    ],

    "Photographie": [
        "Photographie portrait",
        "Photographie produit",
        "Photographie événementielle",
        "Retouche photo",
        "Lightroom",
        "Photoshop",
    ],

    "Rédaction": [
        "Rédaction web",
        "Articles de blog",
        "Copywriting",
        "Descriptions de produits",
        "Rédaction technique",
        "Correction de textes",
    ],

    "Traduction": [
        "Français",
        "Anglais",
        "Créole haïtien",
        "Espagnol",
        "Traduction de documents",
        "Traduction technique",
        "Sous-titrage",
    ],

    "Marketing digital": [
        "Marketing digital",
        "SEO",
        "Google Ads",
        "Email marketing",
        "Marketing de contenu",
        "Stratégie digitale",
        "Génération de leads",
    ],

    "Réseaux sociaux": [
        "Gestion Facebook",
        "Gestion Instagram",
        "Gestion TikTok",
        "Community Management",
        "Création de contenu",
        "Planification de contenu",
        "Publicité sur les réseaux sociaux",
    ],

    "Business": [
        "Business Plan",
        "Étude de marché",
        "Stratégie commerciale",
        "Développement commercial",
        "Conseil en entreprise",
        "Analyse concurrentielle",
    ],

    "Comptabilité": [
        "Comptabilité générale",
        "Saisie comptable",
        "Gestion financière",
        "Facturation",
        "Budget",
        "Excel pour la comptabilité",
    ],

    "Architecture": [
        "Architecture",
        "AutoCAD",
        "Plans 2D",
        "Modélisation 3D",
        "SketchUp",
        "Revit",
        "Plans de construction",
    ],

    "Ingénierie": [
        "Génie civil",
        "Génie électrique",
        "Génie mécanique",
        "Calcul technique",
        "Dessin technique",
        "Conception assistée par ordinateur",
    ],

    "Data & Intelligence artificielle": [
        "Analyse de données",
        "Python Data Science",
        "Excel",
        "SQL",
        "Machine Learning",
        "Data Visualization",
        "Intelligence artificielle",
    ],

    "Administration & assistance": [
        "Assistant virtuel",
        "Saisie de données",
        "Gestion de fichiers",
        "Recherche web",
        "Gestion d'agenda",
        "Support administratif",
    ],

    "Audio & musique": [
        "Montage audio",
        "Mixage audio",
        "Mastering",
        "Production musicale",
        "Voix off",
        "Podcast",
        "Sound Design",
    ],

    "Écriture & édition": [
        "Écriture créative",
        "Édition",
        "Relecture",
        "Correction grammaticale",
        "CV",
        "Lettres de motivation",
        "Mise en page de documents",
    ],

    "Support informatique": [
        "Dépannage informatique",
        "Installation de logiciels",
        "Configuration réseau",
        "Maintenance informatique",
        "Support technique",
        "Sécurité informatique",
    ],
}


class Command(BaseCommand):
    help = "Crée les catégories et les skills de base du marketplace."

    def handle(self, *args, **options):
        categories_created = 0
        categories_existing = 0
        skills_created = 0
        skills_existing = 0

        for category_name, skills in CATEGORIES.items():

            category, created = Category.objects.get_or_create(
                name=category_name,
                defaults={
                    "description": f"Services et compétences en {category_name.lower()}."
                },
            )

            if created:
                categories_created += 1
                self.stdout.write(
                    self.style.SUCCESS(
                        f"Catégorie créée : {category_name}"
                    )
                )
            else:
                categories_existing += 1

            for skill_name in skills:
                skill, created = Skill.objects.get_or_create(
                    name=skill_name,
                    defaults={
                        "description": f"Compétence : {skill_name}.",
                        "category": category,
                    },
                )

                if created:
                    skills_created += 1
                else:
                    skills_existing += 1

        self.stdout.write("")
        self.stdout.write(
            self.style.SUCCESS("=== Seed terminé ===")
        )

        self.stdout.write(
            f"Catégories créées : {categories_created}"
        )
        self.stdout.write(
            f"Catégories déjà existantes : {categories_existing}"
        )
        self.stdout.write(
            f"Skills créés : {skills_created}"
        )
        self.stdout.write(
            f"Skills déjà existants : {skills_existing}"
        )