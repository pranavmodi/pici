export default class CompetitorsPage {
    constructor(container) {
        this.container = container;
        this.api = window.app.api;
    }

    async render() {
        this.container.innerHTML = `
            <div class="space-y-6">
                <h1 class="text-3xl font-bold text-gray-900">Competitor Analysis</h1>

                <div class="card">
                    <h2 class="text-xl font-semibold text-gray-900 mb-4">Find Competitors</h2>
                    <form id="competitor-analysis-form" class="space-y-4">
                        <div>
                            <label class="label">Select Your Firm</label>
                            <select id="firm-select" class="input-field" required>
                                <option value="">Loading firms...</option>
                            </select>
                        </div>
                        <button type="submit" class="btn-primary">Find Competitors</button>
                    </form>
                </div>

                <!-- Loading Indicator -->
                <div id="loading-indicator" class="hidden">
                    <div class="card text-center">
                        <div class="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto mb-4"></div>
                        <p class="text-gray-600">Finding competitors... This may take a few minutes.</p>
                    </div>
                </div>

                <!-- Competitors Results -->
                <div id="competitors-section" class="hidden">
                    <div class="card">
                        <div class="flex justify-between items-center mb-4">
                            <h2 class="text-xl font-semibold text-gray-900">Competitors Found</h2>
                            <button id="get-recommendations-btn" class="btn-secondary">Get AI Recommendations</button>
                        </div>
                        <div id="competitors-list" class="space-y-4">
                            <!-- Competitors will be displayed here -->
                        </div>
                    </div>
                </div>

                <!-- AI Recommendations -->
                <div id="recommendations-section" class="hidden">
                    <div class="card">
                        <h2 class="text-xl font-semibold text-gray-900 mb-4">AI Recommendations</h2>
                        <div id="recommendations-content">
                            <!-- Recommendations will be displayed here -->
                        </div>
                    </div>
                </div>

                <!-- Competitor Comparison -->
                <div id="comparison-section" class="hidden">
                    <div class="card">
                        <h2 class="text-xl font-semibold text-gray-900 mb-4">Competitor Comparison</h2>
                        <div class="overflow-x-auto">
                            <table class="min-w-full divide-y divide-gray-200">
                                <thead class="bg-gray-50">
                                    <tr>
                                        <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Firm</th>
                                        <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Location</th>
                                        <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Practice Areas</th>
                                        <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">ChatGPT Score</th>
                                        <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Actions</th>
                                    </tr>
                                </thead>
                                <tbody id="comparison-table-body" class="bg-white divide-y divide-gray-200">
                                    <!-- Comparison data will be displayed here -->
                                </tbody>
                            </table>
                        </div>
                    </div>
                </div>
            </div>
        `;

        this.setupEventListeners();
        await this.loadFirms();
    }

    setupEventListeners() {
        document.getElementById('competitor-analysis-form').addEventListener('submit', async (e) => {
            e.preventDefault();
            await this.handleCompetitorAnalysis();
        });

        document.getElementById('get-recommendations-btn').addEventListener('click', async () => {
            await this.generateRecommendations();
        });
    }

    async loadFirms() {
        try {
            const firms = await this.api.listFirms();
            const firmOptions = firms.map(firm =>
                `<option value="${firm.id}">${firm.name || 'Unnamed Firm'} - ${firm.location || 'Unknown Location'}</option>`
            ).join('');

            document.getElementById('firm-select').innerHTML =
                '<option value="">Select your firm...</option>' + firmOptions;

            // Pre-select firm if passed in URL
            const urlParams = new URLSearchParams(window.location.search);
            const firmId = urlParams.get('firm');
            if (firmId) {
                document.getElementById('firm-select').value = firmId;
            }
        } catch (error) {
            console.error('Error loading firms:', error);
            document.getElementById('firm-select').innerHTML =
                '<option value="">Error loading firms</option>';
        }
    }

    async handleCompetitorAnalysis() {
        const firmId = document.getElementById('firm-select').value;
        if (!firmId) {
            alert('Please select a firm.');
            return;
        }

        this.showLoading();

        try {
            const result = await this.api.analyzeCompetitors(firmId);
            await this.loadCompetitors(firmId);
            this.currentFirmId = firmId;
        } catch (error) {
            console.error('Error during competitor analysis:', error);
            this.showError('Error finding competitors. Please try again.');
        } finally {
            this.hideLoading();
        }
    }

    async loadCompetitors(firmId) {
        try {
            const result = await this.api.getCompetitors(firmId);
            this.displayCompetitors(result.competitors || []);
        } catch (error) {
            console.error('Error loading competitors:', error);
            this.showError('Error loading competitor data.');
        }
    }

    displayCompetitors(competitors) {
        const competitorsList = document.getElementById('competitors-list');

        if (competitors.length === 0) {
            competitorsList.innerHTML = `
                <div class="text-center py-8">
                    <p class="text-gray-500">No competitors found. Try running the analysis again.</p>
                </div>
            `;
        } else {
            competitorsList.innerHTML = competitors.map(competitor => `
                <div class="border border-gray-200 rounded-lg p-4 hover:bg-gray-50">
                    <div class="flex justify-between items-start">
                        <div class="flex-1">
                            <h3 class="text-lg font-medium text-gray-900">${competitor.name}</h3>
                            <p class="text-sm text-gray-600 mt-1">${competitor.location}</p>
                            <div class="mt-2">
                                <span class="text-sm font-medium text-gray-700">Practice Areas:</span>
                                <div class="flex flex-wrap gap-1 mt-1">
                                    ${(competitor.practice_areas || []).map(area =>
                                        `<span class="inline-block bg-blue-100 text-blue-800 text-xs px-2 py-1 rounded">${area}</span>`
                                    ).join('')}
                                </div>
                            </div>
                            ${competitor.website ? `
                                <p class="text-sm text-gray-600 mt-2">
                                    <a href="${competitor.website}" target="_blank" class="text-primary-600 hover:text-primary-700">
                                        ${competitor.website}
                                    </a>
                                </p>
                            ` : ''}
                        </div>
                        <div class="ml-4 flex-shrink-0">
                            <div class="text-right">
                                <div class="text-sm font-medium text-gray-700">Similarity Score</div>
                                <div class="text-2xl font-bold text-primary-600">${competitor.similarity_score || 'N/A'}</div>
                            </div>
                        </div>
                    </div>
                    <div class="mt-4 flex space-x-2">
                        <button class="text-primary-600 hover:text-primary-700 text-sm" onclick="this.analyzeCompetitorWebsite('${competitor.website}')">
                            Analyze Website
                        </button>
                        <button class="text-primary-600 hover:text-primary-700 text-sm" onclick="this.compareWithFirm('${competitor.id}')">
                            Compare
                        </button>
                    </div>
                </div>
            `).join('');
        }

        this.showCompetitors();
    }

    async generateRecommendations() {
        if (!this.currentFirmId) {
            alert('Please run competitor analysis first.');
            return;
        }

        try {
            const recommendations = await this.api.generateRecommendations(this.currentFirmId, 'competitor');
            this.displayRecommendations(recommendations);
        } catch (error) {
            console.error('Error generating recommendations:', error);
            alert('Error generating recommendations. Please try again.');
        }
    }

    displayRecommendations(recommendations) {
        const recommendationsContent = document.getElementById('recommendations-content');

        recommendationsContent.innerHTML = `
            <div class="space-y-4">
                <div class="bg-green-50 border border-green-200 rounded-md p-4">
                    <h3 class="text-lg font-medium text-green-800">AI Analysis Complete</h3>
                    <p class="text-green-600">Based on competitor analysis and ChatGPT rankings</p>
                </div>
                <div class="prose max-w-none">
                    <div class="bg-white border rounded-lg p-6">
                        <h4 class="text-lg font-medium text-gray-900 mb-3">Recommendations</h4>
                        <div class="space-y-3">
                            ${(recommendations.recommendations || []).map(rec => `
                                <div class="border-l-4 border-blue-500 pl-4">
                                    <p class="text-gray-700">${rec}</p>
                                </div>
                            `).join('')}
                        </div>
                    </div>
                </div>
            </div>
        `;

        document.getElementById('recommendations-section').classList.remove('hidden');
    }

    showLoading() {
        document.getElementById('loading-indicator').classList.remove('hidden');
        document.getElementById('competitors-section').classList.add('hidden');
        document.getElementById('recommendations-section').classList.add('hidden');
    }

    hideLoading() {
        document.getElementById('loading-indicator').classList.add('hidden');
    }

    showCompetitors() {
        document.getElementById('competitors-section').classList.remove('hidden');
    }

    showError(message) {
        const competitorsList = document.getElementById('competitors-list');
        competitorsList.innerHTML = `
            <div class="bg-red-50 border border-red-200 rounded-md p-4">
                <h3 class="text-lg font-medium text-red-800">Error</h3>
                <p class="text-red-600">${message}</p>
            </div>
        `;
        this.showCompetitors();
    }

    destroy() {
        // Cleanup event listeners if needed
    }
}