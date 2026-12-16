<?php

namespace Database\Seeders;

use App\Models\DigitalApplication;
use Illuminate\Database\Seeder;

class GldDigitalApplicationCatalogSeeder extends Seeder
{
    public function run(): void
    {
        $applications = [
            [
                'slug' => 'gld-info',
                'category' => 'Information & communication',
                'name' => 'GLD INFO',
                'description' => 'Actualités officielles, missions, événements, témoignages, galerie et activités de la jeunesse GLD.',
                'icon_key' => 'newspaper',
                'access_type' => 'public',
                'launch_mode' => 'internal',
                'launch_url' => '/info',
                'status' => 'published',
                'is_featured' => true,
                'sort_order' => 10,
            ],
            [
                'slug' => 'gld-formation',
                'category' => 'Formation & capacitation',
                'name' => 'GLD Formation',
                'description' => 'Catalogue des formations publiées et demandes d’inscription aux parcours GLD.',
                'icon_key' => 'graduation-cap',
                'access_type' => 'public',
                'launch_mode' => 'internal',
                'launch_url' => '/formation',
                'status' => 'published',
                'is_featured' => true,
                'sort_order' => 20,
            ],
            [
                'slug' => 'gld-participation',
                'category' => 'Engagement & participation',
                'name' => 'Participation GLD',
                'description' => 'Proposer son engagement, ses compétences, une collaboration missionnaire, un projet ou un partenariat.',
                'icon_key' => 'hand-heart',
                'access_type' => 'public',
                'launch_mode' => 'internal',
                'launch_url' => '/contribuer',
                'status' => 'published',
                'is_featured' => true,
                'sort_order' => 30,
            ],
            [
                'slug' => 'gld-transfer',
                'category' => 'Contributions & transferts',
                'name' => 'GLD Transfer',
                'description' => 'Espace informatif sur les contributions et les transferts. Les transactions restent désactivées jusqu’à validation des partenaires et des exigences réglementaires.',
                'icon_key' => 'arrow-left-right',
                'access_type' => 'public',
                'launch_mode' => 'internal',
                'launch_url' => '/transfer',
                'status' => 'published',
                'is_featured' => false,
                'sort_order' => 40,
            ],
            [
                'slug' => 'gld-ressources',
                'category' => 'Bibliothèque & ressources',
                'name' => 'GLD Ressources',
                'description' => 'Consultez la bibliothèque publique GLD : documents, publications, supports et ressources validées.',
                'icon_key' => 'library',
                'access_type' => 'public',
                'launch_mode' => 'internal',
                'launch_url' => '/ressources',
                'status' => 'published',
                'is_featured' => false,
                'sort_order' => 50,
            ],
            [
                'slug' => 'gld-missions',
                'category' => 'Missions & terrain',
                'name' => 'GLD Missions',
                'description' => 'Découvrez les missions GLD publiées, les actions de terrain et les nouvelles des équipes dans les pays.',
                'icon_key' => 'globe',
                'access_type' => 'public',
                'launch_mode' => 'internal',
                'launch_url' => '/missions',
                'status' => 'published',
                'is_featured' => false,
                'sort_order' => 60,
            ],
            [
                'slug' => 'gld-projets',
                'category' => 'Projets & initiatives',
                'name' => 'GLD Projets',
                'description' => 'Découvrez les projets GLD publiés, leurs objectifs, leurs réalisations et les avancées communiquées publiquement.',
                'icon_key' => 'folder-kanban',
                'access_type' => 'public',
                'launch_mode' => 'internal',
                'launch_url' => '/projets',
                'status' => 'published',
                'is_featured' => false,
                'sort_order' => 70,
            ],
            [
                'slug' => 'gld-collaboration',
                'category' => 'Coordination & collaboration',
                'name' => 'GLD Collaboration',
                'description' => 'Espaces de travail privés, gestion des membres et messagerie d’équipe pour la coordination interne GLD. Accès réservé aux collaborateurs autorisés depuis le tableau de bord.',
                'icon_key' => 'users',
                'access_type' => 'staff',
                'launch_mode' => 'internal',
                'launch_url' => '/dashboard',
                'status' => 'published',
                'is_featured' => false,
                'sort_order' => 80,
            ],
            [
                'slug' => 'gld-rapports-internationaux',
                'category' => 'Pilotage & rapports',
                'name' => 'GLD Rapports internationaux',
                'description' => 'Consultation des indicateurs internationaux GLD et export des rapports au format CSV compatible Excel. Accès réservé aux responsables autorisés depuis le tableau de bord.',
                'icon_key' => 'chart-no-axes-combined',
                'access_type' => 'staff',
                'launch_mode' => 'internal',
                'launch_url' => '/dashboard',
                'status' => 'published',
                'is_featured' => false,
                'sort_order' => 90,
            ],
        ];

        foreach ($applications as $application) {
            $existing = DigitalApplication::query()
                ->where('slug', $application['slug'])
                ->orWhereRaw('LOWER(name) = ?', [mb_strtolower($application['name'])])
                ->first();

            if ($existing) {
                if ($application['slug'] === 'gld-missions' && $existing->status === 'planned') {
                    $existing->update([
                        'description' => 'Découvrez les missions GLD publiées, les actions de terrain et les nouvelles des équipes dans les pays.',
                        'launch_mode' => 'internal',
                        'launch_url' => '/missions',
                        'status' => 'published',
                    ]);
                }
                if ($application['slug'] === 'gld-projets' && $existing->status === 'planned') {
                    $existing->update([
                        'description' => 'Découvrez les projets GLD publiés, leurs objectifs, leurs réalisations et les avancées communiquées publiquement.',
                        'launch_mode' => 'internal',
                        'launch_url' => '/projets',
                        'status' => 'published',
                    ]);
                }
                if ($application['slug'] === 'gld-ressources' && $existing->status === 'planned') {
                    $existing->update([
                        'description' => 'Consultez la bibliothèque publique GLD : documents, publications, supports et ressources validées.',
                        'launch_mode' => 'internal',
                        'launch_url' => '/ressources',
                        'status' => 'published',
                    ]);
                }
                if ($application['slug'] === 'gld-collaboration' && $existing->status === 'planned') {
                    $existing->update([
                        'description' => 'Espaces de travail privés, gestion des membres et messagerie d’équipe pour la coordination interne GLD. Accès réservé aux collaborateurs autorisés depuis le tableau de bord.',
                        'launch_mode' => 'internal',
                        'launch_url' => '/dashboard',
                        'status' => 'published',
                    ]);
                }
                if ($application['slug'] === 'gld-rapports-internationaux' && $existing->status === 'planned') {
                    $existing->update([
                        'description' => 'Consultation des indicateurs internationaux GLD et export des rapports au format CSV compatible Excel. Accès réservé aux responsables autorisés depuis le tableau de bord.',
                        'launch_mode' => 'internal',
                        'launch_url' => '/dashboard',
                        'status' => 'published',
                    ]);
                }
                continue;
            }

            DigitalApplication::create($application);
        }
    }
}
