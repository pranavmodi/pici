export class Router {
    constructor() {
        this.routes = {};
        this.currentRoute = null;
    }

    addRoute(path, pageClass) {
        this.routes[path] = pageClass;
    }

    navigate(path) {
        window.history.pushState(null, null, path);
        this.loadRoute(path);
    }

    loadRoute(path) {
        const PageClass = this.routes[path] || this.routes['/'];
        if (PageClass) {
            const contentElement = document.getElementById('content');
            if (this.currentRoute && this.currentRoute.destroy) {
                this.currentRoute.destroy();
            }
            this.currentRoute = new PageClass(contentElement);
            this.currentRoute.render();
        }
    }

    init() {
        // Handle browser back/forward buttons
        window.addEventListener('popstate', () => {
            this.loadRoute(window.location.pathname);
        });

        // Load initial route
        this.loadRoute(window.location.pathname);
    }
}