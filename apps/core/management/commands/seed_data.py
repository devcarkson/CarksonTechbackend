"""Management command to seed the database with comprehensive test data (6 entries each)."""

import os
import urllib.request
from django.core.management.base import BaseCommand
from django.core.files.base import ContentFile
from django.utils import timezone
from django.utils.text import slugify

from apps.company.models import CompanyInfo, TeamMember, Value, Testimonial
from apps.services.models import ServiceCategory, Service, ServiceCapability, ServiceFeature, ProcessStep
from apps.portfolio.models import ProjectCategory, Project, Industry
from apps.products.models import ProductCategory, Product
from apps.blog.models import Category, Tag, Article, ArticleImage
from apps.core.models import User


class Command(BaseCommand):
    """Seed the database with comprehensive test data (6 per model)."""

    help = 'Populate database with test data for development (6 entries each)'

    PLACEHOLDER_IMAGES = {
        'service': [
            'https://picsum.photos/seed/service1/800/600',
            'https://picsum.photos/seed/service2/800/600',
            'https://picsum.photos/seed/service3/800/600',
            'https://picsum.photos/seed/service4/800/600',
            'https://picsum.photos/seed/service5/800/600',
            'https://picsum.photos/seed/service6/800/600',
        ],
        'project': [
            'https://picsum.photos/seed/project1/800/600',
            'https://picsum.photos/seed/project2/800/600',
            'https://picsum.photos/seed/project3/800/600',
            'https://picsum.photos/seed/project4/800/600',
            'https://picsum.photos/seed/project5/800/600',
            'https://picsum.photos/seed/project6/800/600',
        ],
        'team': [
            'https://picsum.photos/seed/team1/400/400',
            'https://picsum.photos/seed/team2/400/400',
            'https://picsum.photos/seed/team3/400/400',
            'https://picsum.photos/seed/team4/400/400',
            'https://picsum.photos/seed/team5/400/400',
            'https://picsum.photos/seed/team6/400/400',
        ],
        'testimonial': [
            'https://picsum.photos/seed/testimonial1/150/150',
            'https://picsum.photos/seed/testimonial2/150/150',
            'https://picsum.photos/seed/testimonial3/150/150',
            'https://picsum.photos/seed/testimonial4/150/150',
            'https://picsum.photos/seed/testimonial5/150/150',
            'https://picsum.photos/seed/testimonial6/150/150',
        ],
        'blog': [
            'https://picsum.photos/seed/blog1/1200/630',
            'https://picsum.photos/seed/blog2/1200/630',
            'https://picsum.photos/seed/blog3/1200/630',
            'https://picsum.photos/seed/blog4/1200/630',
            'https://picsum.photos/seed/blog5/1200/630',
            'https://picsum.photos/seed/blog6/1200/630',
        ],
        'product': [
            'https://picsum.photos/seed/product1/800/600',
            'https://picsum.photos/seed/product2/800/600',
            'https://picsum.photos/seed/product3/800/600',
            'https://picsum.photos/seed/product4/800/600',
            'https://picsum.photos/seed/product5/800/600',
            'https://picsum.photos/seed/product6/800/600',
        ],
        'industry': [
            'https://picsum.photos/seed/industry1/800/600',
            'https://picsum.photos/seed/industry2/800/600',
            'https://picsum.photos/seed/industry3/800/600',
            'https://picsum.photos/seed/industry4/800/600',
            'https://picsum.photos/seed/industry5/800/600',
            'https://picsum.photos/seed/industry6/800/600',
        ],
        'company': [
            'https://picsum.photos/seed/company1/400/100',
            'https://picsum.photos/seed/favicon/32/32',
            'https://picsum.photos/seed/og1/1200/630',
        ],
    }

    def download_image(self, url, filename):
        """Download image from URL and return ContentFile."""
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=10) as response:
                return ContentFile(response.read(), name=filename)
        except Exception as e:
            self.stdout.write(self.style.WARNING(f'Failed to download {url}: {e}'))
            return None

    def handle(self, *args, **options):
        self.stdout.write('Seeding database with 6 entries per model...')

        # Clear existing data
        self.clear_data()

        # Create all test data (6 each)
        self.create_company_info()
        self.create_users()
        self.create_service_categories_and_services()
        self.create_project_categories_and_projects()
        self.create_industries()
        self.create_product_categories_and_products()
        self.create_blog_data()
        self.create_team_and_values()
        self.create_testimonials()

        self.stdout.write(self.style.SUCCESS('Database seeded successfully with 6 entries per model!'))

    def clear_data(self):
        """Clear existing test data."""
        self.stdout.write('Clearing existing data...')
        Testimonial.objects.all().delete()
        Value.objects.all().delete()
        TeamMember.objects.all().delete()
        ArticleImage.objects.all().delete()
        Article.objects.all().delete()
        Tag.objects.all().delete()
        Category.objects.all().delete()
        Product.objects.all().delete()
        ProductCategory.objects.all().delete()
        Industry.objects.all().delete()
        Project.objects.all().delete()
        ProjectCategory.objects.all().delete()
        Service.objects.all().delete()
        ServiceCategory.objects.all().delete()
        CompanyInfo.objects.all().delete()
        User.objects.all().delete()  # Delete all users including superuser
        self.stdout.write(self.style.WARNING('Existing data cleared.'))

    def create_company_info(self):
        """Create company information singleton with images."""
        self.stdout.write('Creating company info...')
        
        company = CompanyInfo.objects.create(
            name='CarksonTech',
            tagline='Building digital products that scale',
            description=(
                'CarksonTech is a software engineering company specializing in '
                'custom web applications, mobile apps, and digital products. '
                'We help businesses transform their ideas into scalable digital solutions.'
            ),
            mission='To empower businesses through innovative, secure, and scalable software solutions.',
            vision='To be the leading technology partner for companies building the future.',
            founded_year=2020,
            email='hello@carksontech.com',
            phone='+1 (555) 123-4567',
            address='123 Tech Boulevard, Suite 400',
            city='San Francisco',
            country='USA',
            postal_code='94105',
            whatsapp_number='15551234567',
            linkedin_url='https://linkedin.com/company/carksontech',
            twitter_url='https://twitter.com/carksontech',
            github_url='https://github.com/carksontech',
            meta_title='CarksonTech | Custom Software Development & Digital Products',
            meta_description='Expert software engineering for web apps, mobile apps, and digital products. We build scalable solutions for startups and enterprises.',
        )
        
        # Download and attach images
        logo_img = self.download_image(self.PLACEHOLDER_IMAGES['company'][0], 'logo.png')
        if logo_img:
            company.logo.save('logo.png', logo_img, save=True)
        
        favicon_img = self.download_image(self.PLACEHOLDER_IMAGES['company'][1], 'favicon.ico')
        if favicon_img:
            company.favicon.save('favicon.ico', favicon_img, save=True)
        
        og_img = self.download_image(self.PLACEHOLDER_IMAGES['company'][2], 'og-image.png')
        if og_img:
            company.og_image.save('og-image.png', og_img, save=True)
        
        self.stdout.write(self.style.SUCCESS('Company info created with images.'))

    def create_users(self):
        """Create test users."""
        self.stdout.write('Creating users...')
        User.objects.create_superuser(
            username='admin',
            email='admin@carksontech.com',
            password='admin123',
            first_name='Admin',
            last_name='User',
        )
        for i in range(5):
            User.objects.create_user(
                username=f'user{i+1}',
                email=f'user{i+1}@carksontech.com',
                password='test123',
                first_name=f'User{i+1}',
                last_name='Test',
            )
        self.stdout.write(self.style.SUCCESS('Users created (1 admin + 5 regular).'))

    def create_service_categories_and_services(self):
        """Create 6 service categories and 6 services each with images."""
        self.stdout.write('Creating service categories and services...')

        # 6 Categories
        categories_data = [
            {'name': 'Web Development', 'slug': 'web-development', 'description': 'Modern web applications built with React, Vue, Django, and Node.js', 'icon': 'Code', 'color': 'blue', 'order': 1},
            {'name': 'Mobile Development', 'slug': 'mobile-development', 'description': 'Native and cross-platform mobile apps for iOS and Android', 'icon': 'Smartphone', 'color': 'green', 'order': 2},
            {'name': 'AI Integration & Automation', 'slug': 'ai-automation', 'description': 'AI-powered features, LLM integration, and workflow automation', 'icon': 'Zap', 'color': 'purple', 'order': 3},
            {'name': 'Cloud & DevOps', 'slug': 'cloud-devops', 'description': 'Cloud infrastructure, CI/CD pipelines, and container orchestration', 'icon': 'Cloud', 'color': 'orange', 'order': 4},
            {'name': 'E-commerce Solutions', 'slug': 'ecommerce-solutions', 'description': 'Headless commerce, payment integration, and marketplace platforms', 'icon': 'ShoppingCart', 'color': 'emerald', 'order': 5},
            {'name': 'Product Strategy & Design', 'slug': 'product-strategy-design', 'description': 'Product discovery, UX/UI design, and design systems', 'icon': 'PenTool', 'color': 'pink', 'order': 6},
        ]

        categories = {}
        for cat_data in categories_data:
            categories[cat_data['slug']] = ServiceCategory.objects.create(**cat_data)

        # 6 Services
        services_data = [
            {
                'name': 'Custom Web Applications',
                'slug': 'custom-web-applications',
                'category': categories['web-development'],
                'short_description': 'Full-stack web applications tailored to your business needs',
                'full_description': 'We build scalable, secure web applications using modern frameworks like React, Vue, Django, and Node.js. From MVPs to enterprise platforms.',
                'icon': 'Globe',
                'color': 'blue',
                'order': 1,
                'is_featured': True,
                'capabilities': ['React/Vue/Next.js frontend', 'Django/Node.js/FastAPI backend', 'Real-time with WebSockets', 'Progressive Web Apps', 'API design'],
                'features': ['Scalable architecture', 'SEO optimized', 'Accessibility compliant', 'Performance optimized', 'Security hardened'],
                'process_steps': [
                    ('01', 'Discovery', 'Deep dive into requirements and business context', 'Search'),
                    ('02', 'Architecture', 'Technical design and technology selection', 'GitBranch'),
                    ('03', 'Development', 'Iterative building with regular reviews', 'Code'),
                    ('04', 'Testing', 'Automated testing, QA, and performance validation', 'CheckCircle'),
                    ('05', 'Launch', 'Deployment, monitoring, and go-live support', 'Rocket'),
                ],
            },
            {
                'name': 'E-commerce Platforms',
                'slug': 'ecommerce-platforms',
                'category': categories['ecommerce-solutions'],
                'short_description': 'Custom e-commerce solutions with headless commerce architectures',
                'full_description': 'Headless commerce platforms using Shopify Plus, Medusa, or custom solutions. Complete with payment integration, inventory management, and analytics.',
                'icon': 'ShoppingCart',
                'color': 'emerald',
                'order': 2,
                'is_featured': True,
                'capabilities': ['Headless commerce (Shopify, Medusa)', 'Payment gateway integration', 'Inventory & order management', 'Multi-currency & localization', 'Subscription billing'],
                'features': ['Fast checkout', 'Mobile-first design', 'Advanced analytics', 'A/B testing ready', 'PCI DSS compliant'],
                'process_steps': [
                    ('01', 'Strategy', 'Platform selection and technical architecture', 'Globe'),
                    ('02', 'Design', 'UX/UI design for conversion optimization', 'Layout'),
                    ('03', 'Development', 'Frontend, backend, and integrations', 'Code'),
                    ('04', 'Testing', 'Load testing, security audit, UAT', 'Shield'),
                    ('05', 'Launch', 'Go-live and post-launch optimization', 'Rocket'),
                ],
            },
            {
                'name': 'iOS & Android Apps',
                'slug': 'ios-android-apps',
                'category': categories['mobile-development'],
                'short_description': 'Native mobile applications for iOS and Android',
                'full_description': 'Native mobile apps built with Swift, Kotlin, or cross-platform with React Native/Flutter. App Store and Play Store deployment included.',
                'icon': 'Smartphone',
                'color': 'green',
                'order': 3,
                'is_featured': True,
                'capabilities': ['Native iOS (Swift/SwiftUI)', 'Native Android (Kotlin)', 'Cross-platform (React Native)', 'App Store deployment', 'Push notifications'],
                'features': ['Native performance', 'Offline-first', 'Biometric auth', 'App store optimization', 'Analytics & crash reporting'],
                'process_steps': [
                    ('01', 'Discovery', 'Platform strategy and feature prioritization', 'Smartphone'),
                    ('02', 'Design', 'Mobile-first UI/UX design', 'Figma'),
                    ('03', 'Development', 'Native or cross-platform development', 'Code'),
                    ('04', 'Testing', 'Device testing, TestFlight, internal testing', 'CheckCircle'),
                    ('05', 'Release', 'Store submission and release management', 'Rocket'),
                ],
            },
            {
                'name': 'AI-Powered Features',
                'slug': 'ai-powered-features',
                'category': categories['ai-automation'],
                'short_description': 'LLM integration, chatbots, and intelligent automation',
                'full_description': 'Integrate AI into your products with OpenAI, Anthropic, or open-source LLMs. Chatbots, content generation, semantic search, and intelligent workflows.',
                'icon': 'Brain',
                'color': 'purple',
                'order': 4,
                'is_featured': True,
                'capabilities': ['LLM integration (OpenAI, Anthropic)', 'RAG systems', 'AI chatbots', 'Content generation', 'Semantic search'],
                'features': ['Custom model fine-tuning', 'Prompt engineering', 'Cost monitoring', 'Privacy compliant', 'Human-in-the-loop'],
                'process_steps': [
                    ('01', 'Use Case', 'Identify high-impact AI opportunities', 'Zap'),
                    ('02', 'Prototype', 'Rapid PoC with real data', 'FlaskConical'),
                    ('03', 'Development', 'Production-ready AI integration', 'Code'),
                    ('04', 'Evaluation', 'Accuracy testing and guardrails', 'CheckCircle'),
                    ('05', 'Deploy', 'Monitoring, feedback loops, iteration', 'Rocket'),
                ],
            },
            {
                'name': 'Cloud Infrastructure',
                'slug': 'cloud-infrastructure',
                'category': categories['cloud-devops'],
                'short_description': 'AWS, GCP, Azure infrastructure as code with Terraform',
                'full_description': 'Production-grade cloud infrastructure on AWS, GCP, or Azure. Infrastructure as Code with Terraform, Kubernetes orchestration, and multi-environment setups.',
                'icon': 'Cloud',
                'color': 'orange',
                'order': 5,
                'is_featured': True,
                'capabilities': ['AWS/GCP/Azure architecture', 'Terraform IaC', 'Kubernetes (EKS, GKE)', 'Serverless functions', 'Database optimization'],
                'features': ['High availability', 'Auto-scaling', 'Security compliance', 'Cost optimization', 'GitOps workflows'],
                'process_steps': [
                    ('01', 'Assessment', 'Current state and requirements analysis', 'Search'),
                    ('02', 'Architecture', 'Cloud design and technology choices', 'GitBranch'),
                    ('03', 'Implementation', 'IaC development and deployment', 'Code'),
                    ('04', 'Validation', 'Load testing, security review', 'Shield'),
                    ('05', 'Operations', 'Monitoring, alerting, runbooks', 'Activity'),
                ],
            },
            {
                'name': 'Product Design Sprint',
                'slug': 'product-design-sprint',
                'category': categories['product-strategy-design'],
                'short_description': '5-day design sprints for product validation and prototyping',
                'full_description': 'Rapid product validation through 5-day design sprints. Problem framing, ideation, prototyping, and user testing. Deliver clickable prototypes and validated concepts.',
                'icon': 'PenTool',
                'color': 'pink',
                'order': 6,
                'is_featured': False,
                'capabilities': ['Design sprint facilitation', 'Rapid prototyping', 'User testing', 'Concept validation', 'Design system creation'],
                'features': ['5-day sprint format', 'Real user feedback', 'Clickable prototypes', 'Stakeholder alignment', 'Handoff ready'],
                'process_steps': [
                    ('01', 'Understand', 'Map the problem and define goals', 'Target'),
                    ('02', 'Sketch', 'Individual ideation and sketching', 'PenTool'),
                    ('03', 'Decide', 'Vote and choose best concepts', 'Vote'),
                    ('04', 'Prototype', 'Build realistic prototype', 'Code'),
                    ('05', 'Test', 'User testing and validation', 'Users'),
                ],
            },
        ]

        for i, svc_data in enumerate(services_data):
            capabilities = svc_data.pop('capabilities')
            features = svc_data.pop('features')
            process_steps = svc_data.pop('process_steps')

            service = Service.objects.create(**svc_data)

            # Download and attach OG image
            og_img = self.download_image(self.PLACEHOLDER_IMAGES['service'][i], f'{service.slug}-og.png')
            if og_img:
                service.og_image.save(f'{service.slug}-og.png', og_img, save=True)

            for j, cap in enumerate(capabilities):
                ServiceCapability.objects.create(service=service, name=cap, order=j)

            for j, feat in enumerate(features):
                ServiceFeature.objects.create(service=service, name=feat, order=j)

            for j, (step_num, title, desc, icon) in enumerate(process_steps):
                ProcessStep.objects.create(service=service, step_number=step_num, title=title, description=desc, icon=icon, order=j)

        self.stdout.write(self.style.SUCCESS('6 Service categories and 6 services created with images.'))

    def create_project_categories_and_projects(self):
        """Create 6 project categories and 6 projects each with images."""
        self.stdout.write('Creating project categories and projects...')

        # 6 Categories
        categories_data = [
            {'name': 'Web Applications', 'slug': 'web-applications', 'description': 'Custom web applications and platforms', 'order': 1},
            {'name': 'Mobile Apps', 'slug': 'mobile-apps', 'description': 'iOS and Android mobile applications', 'order': 2},
            {'name': 'E-commerce', 'slug': 'ecommerce', 'description': 'E-commerce platforms and marketplaces', 'order': 3},
            {'name': 'SaaS Products', 'slug': 'saas-products', 'description': 'Software-as-a-Service products and platforms', 'order': 4},
            {'name': 'AI & ML Applications', 'slug': 'ai-ml-applications', 'description': 'AI-powered applications and ML pipelines', 'order': 5},
            {'name': 'Enterprise Systems', 'slug': 'enterprise-systems', 'description': 'Large-scale enterprise software systems', 'order': 6},
        ]

        categories = {}
        for cat_data in categories_data:
            categories[cat_data['slug']] = ProjectCategory.objects.create(**cat_data)

        # 6 Projects
        projects_data = [
            {
                'name': 'FinTech Dashboard',
                'slug': 'fintech-dashboard',
                'category': categories['web-applications'],
                'short_description': 'Real-time financial analytics dashboard for investment firms',
                'description': 'A comprehensive dashboard providing real-time portfolio analytics, risk metrics, and regulatory reporting for institutional investors. Built with React, Django, and WebSocket connections for live data.',
                'technologies': 'React, Django, PostgreSQL, WebSockets, Redis, Celery, AWS',
                'contribution': 'Full-stack development, architecture design, DevOps setup',
                'live_url': 'https://demo.carksontech.com/fintech',
                'is_featured': True,
                'completion_date': '2024-03-15',
                'order': 1,
            },
            {
                'name': 'HealthTech Patient Portal',
                'slug': 'healthtech-patient-portal',
                'category': categories['web-applications'],
                'short_description': 'HIPAA-compliant patient management and telehealth platform',
                'description': 'Secure patient portal with appointment scheduling, medical records access, video consultations, and prescription management. Fully HIPAA compliant with audit logging.',
                'technologies': 'React, Node.js, PostgreSQL, WebRTC, AWS, Docker',
                'contribution': 'Backend architecture, video integration, security compliance',
                'live_url': 'https://demo.carksontech.com/healthtech',
                'is_featured': True,
                'completion_date': '2024-01-20',
                'order': 2,
            },
            {
                'name': 'E-commerce Marketplace',
                'slug': 'ecommerce-marketplace',
                'category': categories['ecommerce'],
                'short_description': 'Multi-vendor marketplace with 50k+ products',
                'description': 'Scalable multi-vendor marketplace supporting 50,000+ products, vendor dashboards, commission management, and advanced search. Headless architecture with Medusa.',
                'technologies': 'Next.js, Medusa, PostgreSQL, Redis, Elasticsearch, Vercel',
                'contribution': 'Platform architecture, vendor onboarding, search optimization',
                'live_url': 'https://demo.carksontech.com/marketplace',
                'is_featured': True,
                'completion_date': '2023-11-10',
                'order': 3,
            },
            {
                'name': 'Fitness Tracking App',
                'slug': 'fitness-tracking-app',
                'category': categories['mobile-apps'],
                'short_description': 'Cross-platform fitness app with social features',
                'description': 'React Native fitness application with workout tracking, nutrition logging, social challenges, and wearable integration (Apple Health, Google Fit). 100k+ downloads.',
                'technologies': 'React Native, TypeScript, Firebase, Redux, Apple HealthKit, Google Fit',
                'contribution': 'Mobile architecture, wearable integration, performance optimization',
                'live_url': 'https://apps.apple.com/app/fittrack',
                'is_featured': True,
                'completion_date': '2024-05-01',
                'order': 4,
            },
            {
                'name': 'Project Management SaaS',
                'slug': 'project-management-saas',
                'category': categories['saas-products'],
                'short_description': 'Team collaboration platform with AI-powered insights',
                'description': 'SaaS project management tool with task boards, time tracking, resource planning, and AI-powered project health predictions. Built for agencies and dev teams.',
                'technologies': 'Vue.js, Django, PostgreSQL, Celery, OpenAI API, Docker, Kubernetes',
                'contribution': 'Full product development, AI integration, multi-tenancy',
                'live_url': 'https://demo.carksontech.com/pmtool',
                'is_featured': True,
                'completion_date': '2024-06-15',
                'order': 5,
            },
            {
                'name': 'AI Document Intelligence',
                'slug': 'ai-document-intelligence',
                'category': categories['ai-ml-applications'],
                'short_description': 'Intelligent document processing with LLMs',
                'description': 'Automated document classification, extraction, and validation using LLMs and OCR. Processes invoices, contracts, and forms with 99% accuracy. Reduces manual review by 90%.',
                'technologies': 'Python, FastAPI, OpenAI, Anthropic, Tesseract, PostgreSQL, Redis',
                'contribution': 'ML pipeline, LLM prompt engineering, accuracy optimization',
                'live_url': 'https://demo.carksontech.com/docintel',
                'is_featured': True,
                'completion_date': '2024-08-01',
                'order': 6,
            },
        ]

        for i, proj_data in enumerate(projects_data):
            project = Project.objects.create(**proj_data)

            # Download and attach main image
            img = self.download_image(self.PLACEHOLDER_IMAGES['project'][i], f'{project.slug}-main.jpg')
            if img:
                project.image.save(f'{project.slug}-main.jpg', img, save=True)

            # Download and attach OG image
            og_img = self.download_image(self.PLACEHOLDER_IMAGES['project'][i], f'{project.slug}-og.jpg')
            if og_img:
                project.og_image.save(f'{project.slug}-og.jpg', og_img, save=True)

        self.stdout.write(self.style.SUCCESS('6 Project categories and 6 projects created with images.'))

    def create_industries(self):
        """Create 6 industry sectors with images."""
        self.stdout.write('Creating industries...')

        industries_data = [
            {
                'name': 'FinTech',
                'slug': 'fintech',
                'short_description': 'Financial technology solutions for banking, payments, and investment platforms',
                'full_description': 'We build secure, compliant financial applications including digital banking platforms, payment gateways, investment management tools, and regulatory reporting systems.',
                'icon': 'Landmark',
                'color': 'blue',
                'challenges': 'Regulatory compliance, Security, Real-time processing, Legacy integration',
                'solutions': 'PCI DSS compliance, End-to-end encryption, Event-driven architecture, API modernization',
                'order': 1,
                'is_featured': True,
            },
            {
                'name': 'HealthTech',
                'slug': 'healthtech',
                'short_description': 'Healthcare technology for providers, patients, and medical research',
                'full_description': 'HIPAA-compliant solutions for telehealth, patient management, clinical trials, and medical data analytics. We understand healthcare workflows and regulatory requirements.',
                'icon': 'HeartPulse',
                'color': 'red',
                'challenges': 'HIPAA compliance, Interoperability, Data privacy, Clinical workflows',
                'solutions': 'FHIR integration, Audit logging, Role-based access, Patient consent management',
                'order': 2,
                'is_featured': True,
            },
            {
                'name': 'E-commerce',
                'slug': 'ecommerce',
                'short_description': 'Retail and marketplace platforms for modern commerce',
                'full_description': 'From D2C brands to multi-vendor marketplaces, we build scalable commerce platforms with headless architecture, personalization, and omnichannel capabilities.',
                'icon': 'ShoppingBag',
                'color': 'green',
                'challenges': 'High traffic, Conversion optimization, Inventory sync, Global scaling',
                'solutions': 'Headless commerce, Edge caching, Real-time inventory, Multi-region deployment',
                'order': 3,
                'is_featured': True,
            },
            {
                'name': 'EdTech',
                'slug': 'edtech',
                'short_description': 'Education technology for learning platforms and institutions',
                'full_description': 'Learning management systems, course platforms, assessment tools, and educational apps. SCORM/xAPI compliance, video streaming, and adaptive learning.',
                'icon': 'GraduationCap',
                'color': 'purple',
                'challenges': 'Content delivery, Engagement tracking, Accessibility, Scale',
                'solutions': 'CDN video streaming, Analytics dashboard, WCAG compliance, Auto-scaling',
                'order': 4,
                'is_featured': True,
            },
            {
                'name': 'Manufacturing',
                'slug': 'manufacturing',
                'short_description': 'Industrial software for production, supply chain, and IoT',
                'full_description': 'MES, ERP integrations, IoT platforms, predictive maintenance, and supply chain visibility tools for modern manufacturing operations.',
                'icon': 'Factory',
                'color': 'orange',
                'challenges': 'Legacy systems, Real-time data, OT/IT convergence, Downtime reduction',
                'solutions': 'Edge computing, OPC UA integration, Digital twins, Predictive analytics',
                'order': 5,
                'is_featured': True,
            },
            {
                'name': 'SaaS & B2B',
                'slug': 'saas-b2b',
                'short_description': 'B2B software products and multi-tenant platforms',
                'full_description': 'Multi-tenant SaaS architectures, subscription billing, team collaboration tools, and developer platforms. Product-led growth ready with analytics.',
                'icon': 'Building2',
                'color': 'indigo',
                'challenges': 'Multi-tenancy, Billing complexity, Onboarding, Churn reduction',
                'solutions': 'Row-level security, Stripe/Paddle integration, In-app guidance, Usage analytics',
                'order': 6,
                'is_featured': True,
            },
        ]

        for i, ind_data in enumerate(industries_data):
            industry = Industry.objects.create(**ind_data)
            
            # Download and attach OG image
            og_img = self.download_image(self.PLACEHOLDER_IMAGES['industry'][i], f'{industry.slug}-og.jpg')
            if og_img:
                industry.og_image.save(f'{industry.slug}-og.jpg', og_img, save=True)

        self.stdout.write(self.style.SUCCESS('6 Industries created with images.'))

    def create_product_categories_and_products(self):
        """Create 6 product categories and 6 products each with images."""
        self.stdout.write('Creating product categories and products...')

        # 6 Categories
        categories_data = [
            {'name': 'Developer Tools', 'slug': 'developer-tools', 'description': 'Tools and libraries for software developers', 'icon': 'Code', 'order': 1},
            {'name': 'SaaS Platforms', 'slug': 'saas-platforms', 'description': 'Full-featured SaaS products for businesses', 'icon': 'Box', 'order': 2},
            {'name': 'Mobile Apps', 'slug': 'mobile-apps', 'description': 'Consumer and enterprise mobile applications', 'icon': 'Smartphone', 'order': 3},
            {'name': 'AI Products', 'slug': 'ai-products', 'description': 'AI-powered software products', 'icon': 'Brain', 'order': 4},
            {'name': 'DevOps Tools', 'slug': 'devops-tools', 'description': 'Infrastructure and deployment tools', 'icon': 'Terminal', 'order': 5},
            {'name': 'Design Tools', 'slug': 'design-tools', 'description': 'Design systems and collaboration tools', 'icon': 'Figma', 'order': 6},
        ]

        categories = {}
        for cat_data in categories_data:
            categories[cat_data['slug']] = ProductCategory.objects.create(**cat_data)

        # 6 Products
        products_data = [
            {
                'name': 'DeployFlow',
                'slug': 'deployflow',
                'category': categories['developer-tools'],
                'short_description': 'Zero-config deployment platform for modern web apps',
                'description': 'DeployFlow automatically detects your framework, configures builds, and deploys to edge networks worldwide. Supports Next.js, Remix, Astro, and more.',
                'features': 'Auto framework detection,Edge deployment,Preview deployments,Custom domains,Team collaboration,Analytics',
                'pricing': 'Free tier available, Pro $29/mo',
                'website_url': 'https://deployflow.carksontech.com',
                'documentation_url': 'https://docs.deployflow.carksontech.com',
                'status': 'available',
                'is_featured': True,
                'order': 1,
            },
            {
                'name': 'API Shield',
                'slug': 'api-shield',
                'category': categories['devops-tools'],
                'short_description': 'API security and rate limiting middleware',
                'description': 'Protect your APIs with intelligent rate limiting, threat detection, and automated abuse prevention. Drop-in middleware for Express, FastAPI, Django, and more.',
                'features': 'Rate limiting,Bot detection,API key management,Request validation,Real-time alerts,Dashboard',
                'pricing': 'Starting at $49/month',
                'website_url': 'https://apishield.carksontech.com',
                'documentation_url': 'https://docs.apishield.carksontech.com',
                'status': 'beta',
                'is_featured': True,
                'order': 2,
            },
            {
                'name': 'TeamPulse',
                'slug': 'teampulse',
                'category': categories['saas-platforms'],
                'short_description': 'Employee engagement and pulse surveys for modern teams',
                'description': 'Lightweight, actionable employee engagement platform. Weekly pulse surveys, eNPS tracking, anonymous feedback, and AI-powered insights for managers.',
                'features': 'Weekly pulse surveys,eNPS tracking,Anonymous feedback,AI insights,Slack/Teams integration,Custom questions',
                'pricing': '$4/user/month',
                'website_url': 'https://teampulse.carksontech.com',
                'documentation_url': 'https://docs.teampulse.carksontech.com',
                'status': 'available',
                'is_featured': True,
                'order': 3,
            },
            {
                'name': 'ContentKit',
                'slug': 'contentkit',
                'category': categories['saas-platforms'],
                'short_description': 'Headless CMS with visual editing for marketing teams',
                'description': 'ContentKit gives marketers a visual editor while developers get a clean API. Component-based content modeling, preview deployments, and multi-language support.',
                'features': 'Visual editor,Component modeling,Preview deployments,Multi-language,Webhooks,Role-based access',
                'pricing': 'Starting at $99/month',
                'website_url': 'https://contentkit.carksontech.com',
                'documentation_url': 'https://docs.contentkit.carksontech.com',
                'status': 'development',
                'is_featured': False,
                'order': 4,
            },
            {
                'name': 'CodeReview AI',
                'slug': 'codereview-ai',
                'category': categories['ai-products'],
                'short_description': 'AI-powered code review assistant',
                'description': 'Automated code reviews with contextual suggestions, security scanning, and best practice enforcement. Integrates with GitHub, GitLab, and Bitbucket.',
                'features': 'AI code suggestions,Security scanning,Style enforcement,PR summaries,Custom rules,Team analytics',
                'pricing': 'Free for open source, Team $15/user/mo',
                'website_url': 'https://codereview.ai.carksontech.com',
                'documentation_url': 'https://docs.codereview.ai.carksontech.com',
                'status': 'beta',
                'is_featured': True,
                'order': 5,
            },
            {
                'name': 'DesignSystem Pro',
                'slug': 'designsystem-pro',
                'category': categories['design-tools'],
                'short_description': 'Design system management and documentation platform',
                'description': 'Centralized design system platform with component library, tokens, documentation, and Figma sync. Ensures consistency across products and teams.',
                'features': 'Component library,Design tokens,Figma sync,Version control,Usage analytics,Team workspaces',
                'pricing': 'Starting at $49/month',
                'website_url': 'https://designsystem.carksontech.com',
                'documentation_url': 'https://docs.designsystem.carksontech.com',
                'status': 'available',
                'is_featured': False,
                'order': 6,
            },
        ]

        for i, prod_data in enumerate(products_data):
            product = Product.objects.create(**prod_data)

            # Download and attach main image
            img = self.download_image(self.PLACEHOLDER_IMAGES['product'][i], f'{product.slug}-main.jpg')
            if img:
                product.image.save(f'{product.slug}-main.jpg', img, save=True)

            # Download and attach OG image
            og_img = self.download_image(self.PLACEHOLDER_IMAGES['product'][i], f'{product.slug}-og.jpg')
            if og_img:
                product.og_image.save(f'{product.slug}-og.jpg', og_img, save=True)

        self.stdout.write(self.style.SUCCESS('6 Product categories and 6 products created with images.'))

    def create_blog_data(self):
        """Create 6 blog categories, tags, and 6 articles each with images."""
        self.stdout.write('Creating blog data...')

        # 6 Categories
        categories_data = [
            {'name': 'Technology', 'slug': 'technology', 'description': 'Technical deep-dives and engineering insights', 'color': '#3B82F6', 'order': 1},
            {'name': 'Business', 'slug': 'business', 'description': 'Strategy, growth, and business insights', 'color': '#10B981', 'order': 2},
            {'name': 'Culture', 'slug': 'culture', 'description': 'Team culture, hiring, and remote work', 'color': '#F59E0B', 'order': 3},
            {'name': 'AI & ML', 'slug': 'ai-ml', 'description': 'Artificial intelligence and machine learning', 'color': '#8B5CF6', 'order': 4},
            {'name': 'DevOps', 'slug': 'devops', 'description': 'Infrastructure, deployment, and operations', 'color': '#EC4899', 'order': 5},
            {'name': 'Product', 'slug': 'product', 'description': 'Product management and strategy', 'color': '#06B6D4', 'order': 6},
        ]

        categories = {}
        for cat_data in categories_data:
            categories[cat_data['slug']] = Category.objects.create(**cat_data)

        # Tags
        tags_data = [
            ('React', '#61DAFB'), ('Django', '#092E20'), ('Python', '#3776AB'),
            ('TypeScript', '#3178C6'), ('AWS', '#FF9900'), ('Kubernetes', '#326CE5'),
            ('AI', '#8B5CF6'), ('Startups', '#EC4899'), ('Remote Work', '#06B6D4'),
            ('Engineering', '#64748B'), ('Product', '#F97316'), ('Design', '#F43F5E'),
        ]

        tags = {}
        for name, color in tags_data:
            tag = Tag.objects.create(name=name, slug=slugify(name).lower(), color=color)
            tags[name] = tag

        # 6 Articles
        admin_user = User.objects.filter(is_superuser=True).first()

        articles_data = [
            {
                'title': 'Building Scalable Web Applications with React and Django',
                'slug': 'building-scalable-web-apps-react-django',
                'excerpt': 'A comprehensive guide to architecting full-stack applications that scale from MVP to enterprise.',
                'content': '# Building Scalable Web Applications with React and Django\n\nWhen starting a new web project, choosing the right technology stack is crucial for long-term success. At CarksonTech, we\'ve found that combining React on the frontend with Django on the backend provides an excellent foundation for scalable applications.\n\n## Why React + Django?\n\nReact\'s component-based architecture makes it easy to build reusable UI components, while Django\'s "batteries included" approach gives you authentication, admin interfaces, and ORM out of the box.\n\n## Architecture Patterns\n\n### API-First Design\nBuild your Django backend as a RESTful API or GraphQL endpoint. This decouples frontend and backend, allowing independent deployment and scaling.\n\n### Authentication\nUse JWT tokens with Django REST Framework for stateless authentication. Store tokens securely in HttpOnly cookies on the frontend.\n\n## Deployment Considerations\n\nDeploy frontend to Vercel or Netlify for edge caching, and backend to AWS/GCP with container orchestration. Use CDN for static assets and configure proper caching headers.\n\n## Conclusion\n\nThis stack has served us well across dozens of projects. The key is investing in proper architecture from day one.',
                'status': 'published',
                'is_featured': True,
                'author': admin_user,
                'category': categories['technology'],
                'published_at': timezone.now(),
                'tags': ['React', 'Django', 'Python', 'Engineering'],
            },
            {
                'title': 'How We Reduced API Response Times by 80%',
                'slug': 'reduced-api-response-times-80-percent',
                'excerpt': 'Performance optimization techniques that transformed our API from sluggish to lightning fast.',
                'content': '# How We Reduced API Response Times by 80%\n\nAPI performance directly impacts user experience. Here\'s how we systematically improved our API response times.\n\n## The Problem\n\nOur API was averaging 1.2s response times. Users noticed delays, and conversion rates were suffering.\n\n## Our Approach\n\n### 1. Database Query Optimization\nUsed Django\'s `select_related` and `prefetch_related` to eliminate N+1 queries. Added database indexes on frequently filtered columns.\n\n### 2. Caching Strategy\nImplemented Redis caching for expensive computations and frequently accessed data. Used cache-aside pattern with TTL-based invalidation.\n\n### 3. Pagination and Filtering\nImplemented cursor-based pagination for large datasets. Added database-level filtering instead of filtering in Python.\n\n### 4. Async Processing\nMoved non-critical operations (emails, notifications, analytics) to Celery background tasks.\n\n## Results\n\n- Average response time: 1.2s → 240ms (80% improvement)\n- 95th percentile: 3.5s → 650ms\n- Database CPU utilization: 65% → 25%\n\n## Key Takeaways\n\nProfile before optimizing. Use Django Debug Toolbar and APM tools to identify bottlenecks. Small changes compound into massive improvements.',
                'status': 'published',
                'is_featured': True,
                'author': admin_user,
                'category': categories['technology'],
                'published_at': timezone.now(),
                'tags': ['Python', 'Django', 'Engineering', 'AWS'],
            },
            {
                'title': 'Remote-First Culture: Lessons from 4 Years',
                'slug': 'remote-first-culture-lessons',
                'excerpt': 'What we\'ve learned about building a thriving remote engineering culture.',
                'content': '# Remote-First Culture: Lessons from 4 Years\n\nSince 2020, we\'ve been a fully remote company. Here are the practices that work for us.\n\n## Communication\n\nDefault to asynchronous communication. Use synchronous meetings only for:\n- Complex architectural decisions\n- Team bonding\n- Incident response\n\n## Documentation\n\nEverything is documented: decisions, processes, onboarding, runbooks. If it\'s not written down, it doesn\'t exist.\n\n## Trust and Autonomy\n\nHire senior engineers and trust them. Measure outcomes, not hours. Flexible schedules enable deep work.\n\n## Tooling\n\n- Linear for project management\n- Slack for async communication\n- Notion for documentation\n- GitHub for code review\n\n## Results\n\nWe\'ve maintained high productivity, low turnover, and high employee satisfaction. Remote work isn\'t a compromise—it\'s a competitive advantage when done right.',
                'status': 'published',
                'is_featured': False,
                'author': admin_user,
                'category': categories['culture'],
                'published_at': timezone.now(),
                'tags': ['Remote Work', 'Culture', 'Startups'],
            },
            {
                'title': 'Choosing the Right Database for Your Startup',
                'slug': 'choosing-right-database-startup',
                'excerpt': 'PostgreSQL, MySQL, MongoDB, or something else? A decision framework for early-stage companies.',
                'content': '# Choosing the Right Database for Your Startup\n\nDatabase choice impacts development speed, scaling, and operational burden. Here\'s our decision framework.\n\n## Start with PostgreSQL\n\nFor 90% of startups, PostgreSQL is the right choice:\n- ACID compliance for data integrity\n- Rich data types (JSONB, arrays, ranges)\n- Excellent tooling and ecosystem\n- Scales vertically and horizontally\n\n## When to Consider Alternatives\n\n### MySQL\nIf your team has deep MySQL expertise or you need specific MySQL features.\n\n### MongoDB\nIf your data is truly unstructured and schema changes frequently. But consider PostgreSQL JSONB first.\n\n### Specialized Databases\n- Time-series: TimescaleDB (PostgreSQL extension)\n- Search: Elasticsearch/OpenSearch\n- Analytics: ClickHouse\n- Cache: Redis\n\n## Migration Strategy\n\nStart simple. Add specialized databases only when you have a proven need. Premature optimization kills startups.',
                'status': 'published',
                'is_featured': False,
                'author': admin_user,
                'category': categories['technology'],
                'published_at': timezone.now(),
                'tags': ['Python', 'Engineering', 'AWS'],
            },
            {
                'title': 'Pricing Your SaaS: Value-Based vs Cost-Plus',
                'slug': 'pricing-saas-value-based-cost-plus',
                'excerpt': 'Why value-based pricing wins for B2B SaaS and how to implement it.',
                'content': '# Pricing Your SaaS: Value-Based vs Cost-Plus\n\nMost startups underprice their product. Here\'s why value-based pricing works better.\n\n## The Problem with Cost-Plus\n\nCost-plus pricing (cost + margin) ignores what customers are willing to pay. It leaves money on the table and attracts price-sensitive customers who churn.\n\n## Value-Based Pricing\n\nPrice based on the value you deliver:\n- Revenue generated for customer\n- Cost savings achieved\n- Time saved\n- Risk reduced\n\n## Implementation\n\n1. **Quantify value**: Interview customers, calculate ROI\n2. **Segment**: Different customer segments = different value\n3. **Package**: Create tiers aligned with value metrics\n4. **Test**: A/B test pricing with new prospects\n\n## Our Results\n\nSwitching to value-based pricing increased our average contract value by 3x while reducing sales cycle length. Customers who understand the value happily pay premium prices.',
                'status': 'published',
                'is_featured': True,
                'author': admin_user,
                'category': categories['business'],
                'published_at': timezone.now(),
                'tags': ['Startups', 'Business', 'Product'],
            },
            {
                'title': 'Kubernetes in Production: Lessons Learned',
                'slug': 'kubernetes-production-lessons-learned',
                'excerpt': 'Real-world insights from running Kubernetes at scale for 3 years.',
                'content': '# Kubernetes in Production: Lessons Learned\n\nRunning Kubernetes in production is different from tutorials. Here are our hard-won lessons.\n\n## Start Simple\n\nDon\'t over-engineer from day one. Start with managed Kubernetes (EKS, GKE, AKS) and basic deployments. Add complexity only when needed.\n\n## Resource Management\n\n- Set resource requests/limits on every pod\n- Use Vertical Pod Autoscaler for right-sizing\n- Monitor container memory/CPU with Prometheus\n\n## Networking\n\n- Use CNI plugins (Calico, Cilium) for network policies\n- Implement service mesh (Istio/Linkerd) for mTLS and observability\n- External DNS and cert-manager for TLS automation\n\n## Reliability\n\n- PodDisruptionBudgets for high availability\n- PodTopologySpreadConstraints for zone distribution\n- Regular chaos engineering (Litmus, Chaos Mesh)\n\n## Cost Optimization\n\n- Spot instances for fault-tolerant workloads\n- Cluster autoscaler with proper node groups\n- Kubecost for chargeback/showback\n\n## Key Takeaway\n\nKubernetes is a platform, not a product. Invest in platform engineering to make it usable for developers.',
                'status': 'published',
                'is_featured': True,
                'author': admin_user,
                'category': categories['devops'],
                'published_at': timezone.now(),
                'tags': ['Kubernetes', 'AWS', 'Engineering', 'DevOps'],
            },
        ]

        for i, art_data in enumerate(articles_data):
            tag_names = art_data.pop('tags', [])
            article = Article.objects.create(**art_data)
            
            # Download and attach featured image
            feat_img = self.download_image(self.PLACEHOLDER_IMAGES['blog'][i], f'{article.slug}-featured.jpg')
            if feat_img:
                article.featured_image.save(f'{article.slug}-featured.jpg', feat_img, save=True)
            
            # Download and attach OG image
            og_img = self.download_image(self.PLACEHOLDER_IMAGES['blog'][i], f'{article.slug}-og.jpg')
            if og_img:
                article.og_image.save(f'{article.slug}-og.jpg', og_img, save=True)
            
            if tag_names:
                article.tags.set([tags[name] for name in tag_names if name in tags])

        self.stdout.write(self.style.SUCCESS('6 Blog categories, tags, and 6 articles created with images.'))

    def create_team_and_values(self):
        """Create 6 team members and 6 company values with images."""
        self.stdout.write('Creating team and values...')

        # 6 Team Members
        team_data = [
            {
                'name': 'Sarah Chen',
                'role': 'leadership',
                'title': 'CEO & Co-founder',
                'bio': 'Former Google engineer with 15+ years building scalable systems. Passionate about developer experience and team culture.',
                'email': 'sarah@carksontech.com',
                'linkedin_url': 'https://linkedin.com/in/sarahchen',
                'twitter_url': 'https://twitter.com/sarahchen',
                'github_url': 'https://github.com/sarahchen',
                'order': 1,
            },
            {
                'name': 'Marcus Johnson',
                'role': 'leadership',
                'title': 'CTO & Co-founder',
                'bio': 'Ex-Stripe, AWS solutions architect. Expert in distributed systems, cloud architecture, and security.',
                'email': 'marcus@carksontech.com',
                'linkedin_url': 'https://linkedin.com/in/marcusjohnson',
                'twitter_url': 'https://twitter.com/marcusj',
                'github_url': 'https://github.com/marcusj',
                'order': 2,
            },
            {
                'name': 'Emily Rodriguez',
                'role': 'engineering',
                'title': 'VP of Engineering',
                'bio': 'Led engineering teams at Series B startups. Advocate for inclusive engineering practices and mentorship.',
                'email': 'emily@carksontech.com',
                'linkedin_url': 'https://linkedin.com/in/emilyrodriguez',
                'github_url': 'https://github.com/emilyr',
                'order': 3,
            },
            {
                'name': 'David Kim',
                'role': 'engineering',
                'title': 'Senior Staff Engineer',
                'bio': 'Full-stack expert specializing in React, Django, and cloud-native architectures. Open source contributor.',
                'email': 'david@carksontech.com',
                'linkedin_url': 'https://linkedin.com/in/davidkim',
                'github_url': 'https://github.com/davidkim',
                'order': 4,
            },
            {
                'name': 'Lisa Thompson',
                'role': 'design',
                'title': 'Head of Design',
                'bio': 'Design leader with background in both consumer and B2B products. Focus on accessibility and design systems.',
                'email': 'lisa@carksontech.com',
                'linkedin_url': 'https://linkedin.com/in/lisathompson',
                'twitter_url': 'https://twitter.com/lisadesigns',
                'order': 5,
            },
            {
                'name': 'Alex Turner',
                'role': 'product',
                'title': 'Product Manager',
                'bio': 'Former founder, now building products developers love. Data-driven product decisions and user research.',
                'email': 'alex@carksontech.com',
                'linkedin_url': 'https://linkedin.com/in/alexturner',
                'github_url': 'https://github.com/alexturner',
                'order': 6,
            },
        ]

        for i, member_data in enumerate(team_data):
            member = TeamMember.objects.create(**member_data)
            
            # Download and attach photo
            photo = self.download_image(self.PLACEHOLDER_IMAGES['team'][i], f'{member.name.lower().replace(" ", "-")}.jpg')
            if photo:
                member.photo.save(f'{member.name.lower().replace(" ", "-")}.jpg', photo, save=True)

        # 6 Values
        values_data = [
            {
                'title': 'Engineering Excellence',
                'description': 'We write clean, tested, maintainable code. We invest in architecture, automation, and continuous learning.',
                'icon': 'Code',
                'order': 1,
            },
            {
                'title': 'Customer Obsession',
                'description': 'Every decision starts with the customer. We listen deeply, iterate fast, and deliver measurable value.',
                'icon': 'Users',
                'order': 2,
            },
            {
                'title': 'Radical Transparency',
                'description': 'Open salaries, open roadmaps, open feedback. Trust is built through honesty and shared context.',
                'icon': 'Eye',
                'order': 3,
            },
            {
                'title': 'Sustainable Pace',
                'description': 'No crunch culture. We optimize for long-term velocity through rest, focus time, and realistic planning.',
                'icon': 'Coffee',
                'order': 4,
            },
            {
                'title': 'Diverse Perspectives',
                'description': 'Best ideas come from different viewpoints. We actively build inclusive teams and seek contrary opinions.',
                'icon': 'Globe',
                'order': 5,
            },
            {
                'title': 'Ship to Learn',
                'description': 'Real feedback beats perfect plans. We ship small, measure impact, and iterate based on evidence.',
                'icon': 'Rocket',
                'order': 6,
            },
        ]

        for val_data in values_data:
            Value.objects.create(**val_data)

        self.stdout.write(self.style.SUCCESS('6 Team members and 6 values created with images.'))

    def create_testimonials(self):
        """Create 6 client testimonials with images."""
        self.stdout.write('Creating testimonials...')

        testimonials_data = [
            {
                'client_name': 'Jennifer Martinez',
                'client_title': 'VP of Engineering',
                'client_company': 'FinFlow Inc.',
                'content': 'CarksonTech delivered our fintech dashboard ahead of schedule and under budget. Their expertise in real-time data visualization and regulatory compliance was exactly what we needed.',
                'rating': 5,
                'is_featured': True,
                'order': 1,
            },
            {
                'client_name': 'Dr. Robert Kim',
                'client_title': 'Chief Medical Officer',
                'client_company': 'MediConnect Health',
                'content': 'The patient portal they built transformed our practice. HIPAA compliance was handled seamlessly, and our patients love the telehealth integration. Truly a partner, not just a vendor.',
                'rating': 5,
                'is_featured': True,
                'order': 2,
            },
            {
                'client_name': 'Amanda Foster',
                'client_title': 'Founder & CEO',
                'client_company': 'StyleMarket',
                'content': 'Our multi-vendor marketplace handles 50k+ products with zero downtime. CarksonTech\'s headless commerce architecture scaled effortlessly through Black Friday traffic spikes.',
                'rating': 5,
                'is_featured': True,
                'order': 3,
            },
            {
                'client_name': 'James Chen',
                'client_title': 'CTO',
                'client_company': 'EduTech Solutions',
                'content': 'They built our LMS from scratch with video streaming, assessments, and analytics. The SCORM compliance saved us months of work. Outstanding technical depth and communication.',
                'rating': 5,
                'is_featured': False,
                'order': 4,
            },
            {
                'client_name': 'Maria Santos',
                'client_title': 'Director of Product',
                'client_company': 'TeamSync',
                'content': 'DeployFlow (their developer tool) cut our deployment time from 30 minutes to 3 minutes. Their team operates at a level of professionalism rare in the agency world.',
                'rating': 5,
                'is_featured': False,
                'order': 5,
            },
            {
                'client_name': 'David Park',
                'client_title': 'Founder',
                'client_company': 'LogiChain',
                'content': 'CarksonTech built our supply chain visibility platform with real-time IoT tracking. Their expertise in edge computing and industrial protocols was crucial for our hardware integration.',
                'rating': 5,
                'is_featured': True,
                'order': 6,
            },
        ]

        for i, test_data in enumerate(testimonials_data):
            testimonial = Testimonial.objects.create(**test_data)
            
            # Download and attach client photo
            photo = self.download_image(self.PLACEHOLDER_IMAGES['testimonial'][i], f'testimonial-{i+1}.jpg')
            if photo:
                testimonial.photo.save(f'testimonial-{i+1}.jpg', photo, save=True)
            
            # Download and attach company logo
            logo = self.download_image(self.PLACEHOLDER_IMAGES['testimonial'][i], f'company-logo-{i+1}.png')
            if logo:
                testimonial.company_logo.save(f'company-logo-{i+1}.png', logo, save=True)

        self.stdout.write(self.style.SUCCESS('6 Testimonials created with images.'))