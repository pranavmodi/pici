export default class DashboardPage {
    constructor(container) {
        this.container = container;
        this.api = window.app.api;
    }

    async render() {
        this.container.innerHTML = `
            <div class="space-y-6">
                <div class="flex justify-between items-center">
                    <h1 class="text-3xl font-bold text-gray-900">Dashboard</h1>
                    <button id="add-firm-btn" class="btn-primary">Add New Firm</button>
                </div>

                <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
                    <div class="card">
                        <h3 class="text-lg font-medium text-gray-900 mb-2">Total Firms</h3>
                        <p class="text-3xl font-bold text-primary-600" id="total-firms">-</p>
                    </div>

                    <div class="card">
                        <h3 class="text-lg font-medium text-gray-900 mb-2">Analyses Completed</h3>
                        <p class="text-3xl font-bold text-primary-600" id="total-analyses">-</p>
                    </div>

                    <div class="card">
                        <h3 class="text-lg font-medium text-gray-900 mb-2">Avg. Competitors Found</h3>
                        <p class="text-3xl font-bold text-primary-600" id="avg-competitors">-</p>
                    </div>
                </div>

                <div class="card">
                    <h2 class="text-xl font-semibold text-gray-900 mb-4">Recent Firms</h2>
                    <div id="firms-list" class="space-y-4">
                        <div class="animate-pulse">
                            <div class="h-4 bg-gray-200 rounded w-3/4 mb-2"></div>
                            <div class="h-4 bg-gray-200 rounded w-1/2"></div>
                        </div>
                    </div>
                </div>

                <!-- Add Firm Modal -->
                <div id="add-firm-modal" class="fixed inset-0 bg-gray-600 bg-opacity-50 hidden">
                    <div class="flex items-center justify-center min-h-screen p-4">
                        <div class="bg-white rounded-lg max-w-md w-full p-6">
                            <h3 class="text-lg font-medium text-gray-900 mb-4">Add New Firm</h3>
                            <form id="add-firm-form" class="space-y-4">
                                <div>
                                    <label class="label">Firm Name</label>
                                    <input type="text" id="firm-name" class="input-field" required>
                                </div>
                                <div>
                                    <label class="label">Location</label>
                                    <input type="text" id="firm-location" class="input-field" required>
                                </div>
                                <div>
                                    <label class="label">Website URL</label>
                                    <input type="url" id="firm-website" class="input-field">
                                </div>
                                <div>
                                    <label class="label">Practice Areas (comma-separated)</label>
                                    <textarea id="firm-practice-areas" class="input-field" rows="3"></textarea>
                                </div>
                                <div class="flex justify-end space-x-3">
                                    <button type="button" id="cancel-add-firm" class="btn-secondary">Cancel</button>
                                    <button type="submit" class="btn-primary">Add Firm</button>
                                </div>
                            </form>
                        </div>
                    </div>
                </div>
            </div>
        `;

        this.setupEventListeners();
        await this.loadDashboardData();
    }

    setupEventListeners() {
        document.getElementById('add-firm-btn').addEventListener('click', () => {
            document.getElementById('add-firm-modal').classList.remove('hidden');
        });

        document.getElementById('cancel-add-firm').addEventListener('click', () => {
            document.getElementById('add-firm-modal').classList.add('hidden');
        });

        document.getElementById('add-firm-form').addEventListener('submit', async (e) => {
            e.preventDefault();
            await this.handleAddFirm();
        });
    }

    async loadDashboardData() {
        try {
            const firms = await this.api.listFirms(0, 10);
            this.displayFirms(firms);
            document.getElementById('total-firms').textContent = firms.length;
        } catch (error) {
            console.error('Error loading dashboard data:', error);
            document.getElementById('firms-list').innerHTML =
                '<p class="text-red-600">Error loading firms. Please check if the backend is running.</p>';
        }
    }

    displayFirms(firms) {
        const firmsList = document.getElementById('firms-list');

        if (firms.length === 0) {
            firmsList.innerHTML = '<p class="text-gray-500">No firms added yet. Click "Add New Firm" to get started.</p>';
            return;
        }

        firmsList.innerHTML = firms.map(firm => `
            <div class="border-l-4 border-primary-500 pl-4 py-2">
                <h4 class="font-medium text-gray-900">${firm.name || 'Unnamed Firm'}</h4>
                <p class="text-sm text-gray-600">${firm.location || 'Location not specified'}</p>
                <div class="mt-2 space-x-2">
                    <button class="text-primary-600 hover:text-primary-700 text-sm" onclick="window.app.router.navigate('/competitors?firm=${firm.id}')">
                        View Competitors
                    </button>
                    <button class="text-primary-600 hover:text-primary-700 text-sm" onclick="window.app.router.navigate('/analysis?firm=${firm.id}')">
                        Analyze
                    </button>
                </div>
            </div>
        `).join('');
    }

    async handleAddFirm() {
        const formData = {
            name: document.getElementById('firm-name').value,
            location: document.getElementById('firm-location').value,
            website: document.getElementById('firm-website').value,
            practice_areas: document.getElementById('firm-practice-areas').value.split(',').map(area => area.trim())
        };

        try {
            await this.api.createFirm(formData);
            document.getElementById('add-firm-modal').classList.add('hidden');
            document.getElementById('add-firm-form').reset();
            await this.loadDashboardData();
        } catch (error) {
            console.error('Error adding firm:', error);
            alert('Error adding firm. Please try again.');
        }
    }

    destroy() {
        // Cleanup event listeners if needed
    }
}