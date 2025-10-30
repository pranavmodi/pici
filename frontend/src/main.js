import { Router } from './utils/router.js';
import { API } from './utils/api.js';
import DashboardPage from './pages/dashboard.js';
import AnalysisPage from './pages/analysis.js';
import CompetitorsPage from './pages/competitors.js';

class App {
    constructor() {
        this.router = new Router();
        this.api = new API();
        this.init();
    }

    init() {
        // Initialize router
        this.router.addRoute('/', DashboardPage);
        this.router.addRoute('/dashboard', DashboardPage);
        this.router.addRoute('/analysis', AnalysisPage);
        this.router.addRoute('/competitors', CompetitorsPage);

        // Set up navigation
        this.setupNavigation();

        // Start router
        this.router.init();
    }

    setupNavigation() {
        document.getElementById('nav-dashboard').addEventListener('click', () => {
            this.router.navigate('/dashboard');
            this.setActiveNav('nav-dashboard');
        });

        document.getElementById('nav-analysis').addEventListener('click', () => {
            this.router.navigate('/analysis');
            this.setActiveNav('nav-analysis');
        });

        document.getElementById('nav-competitors').addEventListener('click', () => {
            this.router.navigate('/competitors');
            this.setActiveNav('nav-competitors');
        });
    }

    setActiveNav(activeId) {
        // Remove active styles from all nav items
        document.querySelectorAll('[id^="nav-"]').forEach(item => {
            item.classList.remove('text-primary-600');
            item.classList.add('text-gray-500');
        });

        // Add active styles to current nav item
        const activeItem = document.getElementById(activeId);
        activeItem.classList.remove('text-gray-500');
        activeItem.classList.add('text-primary-600');
    }
}

// Initialize app when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.app = new App();
});