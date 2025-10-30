export default class AnalysisPage {
    constructor(container) {
        this.container = container;
        this.api = window.app.api;
    }

    async render() {
        this.container.innerHTML = `
            <div class="space-y-6">
                <h1 class="text-3xl font-bold text-gray-900">Competition Analysis</h1>

                <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
                    <!-- ChatGPT Ranking Analysis -->
                    <div class="card">
                        <h2 class="text-xl font-semibold text-gray-900 mb-4">ChatGPT Ranking Analysis</h2>
                        <form id="ranking-analysis-form" class="space-y-4">
                            <div>
                                <label class="label">Select Firm</label>
                                <select id="firm-select" class="input-field" required>
                                    <option value="">Loading firms...</option>
                                </select>
                            </div>
                            <div>
                                <label class="label">Search Queries (one per line)</label>
                                <textarea id="search-queries" class="input-field" rows="4"
                                    placeholder="personal injury lawyer [city]&#10;car accident attorney [city]&#10;medical malpractice lawyer [city]"></textarea>
                            </div>
                            <button type="submit" class="btn-primary w-full">Start Ranking Analysis</button>
                        </form>
                    </div>

                    <!-- Website Analysis -->
                    <div class="card">
                        <h2 class="text-xl font-semibold text-gray-900 mb-4">Website SEO Analysis</h2>
                        <form id="website-analysis-form" class="space-y-4">
                            <div>
                                <label class="label">Select Firm</label>
                                <select id="website-firm-select" class="input-field" required>
                                    <option value="">Loading firms...</option>
                                </select>
                            </div>
                            <div>
                                <label class="label">Website URL</label>
                                <input type="url" id="website-url" class="input-field"
                                    placeholder="https://example.com" required>
                            </div>
                            <button type="submit" class="btn-primary w-full">Analyze Website</button>
                        </form>
                    </div>
                </div>

                <!-- Results Section -->
                <div id="results-section" class="hidden">
                    <div class="card">
                        <h2 class="text-xl font-semibold text-gray-900 mb-4">Analysis Results</h2>
                        <div id="results-content">
                            <!-- Results will be displayed here -->
                        </div>
                    </div>
                </div>

                <!-- Loading Indicator -->
                <div id="loading-indicator" class="hidden">
                    <div class="card text-center">
                        <div class="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto mb-4"></div>
                        <p class="text-gray-600">Analyzing... This may take a few minutes.</p>
                    </div>
                </div>

                <!-- Recent Analyses -->
                <div class="card">
                    <h2 class="text-xl font-semibold text-gray-900 mb-4">Recent Analyses</h2>
                    <div id="recent-analyses" class="space-y-4">
                        <div class="animate-pulse">
                            <div class="h-4 bg-gray-200 rounded w-3/4 mb-2"></div>
                            <div class="h-4 bg-gray-200 rounded w-1/2"></div>
                        </div>
                    </div>
                </div>
            </div>
        `;

        this.setupEventListeners();
        await this.loadFirms();
    }

    setupEventListeners() {
        document.getElementById('ranking-analysis-form').addEventListener('submit', async (e) => {
            e.preventDefault();
            await this.handleRankingAnalysis();
        });

        document.getElementById('website-analysis-form').addEventListener('submit', async (e) => {
            e.preventDefault();
            await this.handleWebsiteAnalysis();
        });
    }

    async loadFirms() {
        try {
            const firms = await this.api.listFirms();
            const firmOptions = firms.map(firm =>
                `<option value="${firm.id}">${firm.name || 'Unnamed Firm'} - ${firm.location || 'Unknown Location'}</option>`
            ).join('');

            document.getElementById('firm-select').innerHTML =
                '<option value="">Select a firm...</option>' + firmOptions;
            document.getElementById('website-firm-select').innerHTML =
                '<option value="">Select a firm...</option>' + firmOptions;
        } catch (error) {
            console.error('Error loading firms:', error);
            document.getElementById('firm-select').innerHTML =
                '<option value="">Error loading firms</option>';
            document.getElementById('website-firm-select').innerHTML =
                '<option value="">Error loading firms</option>';
        }
    }

    async handleRankingAnalysis() {
        const firmId = document.getElementById('firm-select').value;
        const queriesText = document.getElementById('search-queries').value;
        const queries = queriesText.split('\\n').filter(q => q.trim());

        if (!firmId || queries.length === 0) {
            alert('Please select a firm and enter search queries.');
            return;
        }

        this.showLoading();

        try {
            const result = await this.api.analyzeChatGPTRankings(firmId, queries);
            await this.displayRankingResults(result);
        } catch (error) {
            console.error('Error during ranking analysis:', error);
            this.showError('Error performing ranking analysis. Please try again.');
        } finally {
            this.hideLoading();
        }
    }

    async handleWebsiteAnalysis() {
        const firmId = document.getElementById('website-firm-select').value;
        const websiteUrl = document.getElementById('website-url').value;

        if (!firmId || !websiteUrl) {
            alert('Please select a firm and enter a website URL.');
            return;
        }

        this.showLoading();

        try {
            const result = await this.api.analyzeWebsite(firmId, websiteUrl);
            await this.displayWebsiteResults(result);
        } catch (error) {
            console.error('Error during website analysis:', error);
            this.showError('Error performing website analysis. Please try again.');
        } finally {
            this.hideLoading();
        }
    }

    async displayRankingResults(result) {
        const resultsContent = document.getElementById('results-content');
        resultsContent.innerHTML = `
            <div class="space-y-4">
                <div class="bg-green-50 border border-green-200 rounded-md p-4">
                    <h3 class="text-lg font-medium text-green-800">Ranking Analysis Completed</h3>
                    <p class="text-green-600">Analysis ID: ${result.analysis_id}</p>
                </div>
                <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div class="bg-blue-50 p-4 rounded-md">
                        <h4 class="font-medium text-blue-800">Rankings Found</h4>
                        <p class="text-2xl font-bold text-blue-600">${result.rankings?.length || 0}</p>
                    </div>
                    <div class="bg-purple-50 p-4 rounded-md">
                        <h4 class="font-medium text-purple-800">Search Queries</h4>
                        <p class="text-2xl font-bold text-purple-600">${result.rankings?.length || 0}</p>
                    </div>
                </div>
                <button class="btn-primary" onclick="this.viewDetailedResults('${result.analysis_id}')">
                    View Detailed Results
                </button>
            </div>
        `;
        this.showResults();
    }

    async displayWebsiteResults(result) {
        const resultsContent = document.getElementById('results-content');
        resultsContent.innerHTML = `
            <div class="space-y-4">
                <div class="bg-green-50 border border-green-200 rounded-md p-4">
                    <h3 class="text-lg font-medium text-green-800">Website Analysis Completed</h3>
                    <p class="text-green-600">Analysis ID: ${result.analysis_id}</p>
                </div>
                <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div class="bg-blue-50 p-4 rounded-md">
                        <h4 class="font-medium text-blue-800">SEO Score</h4>
                        <p class="text-2xl font-bold text-blue-600">${result.seo_score || 'N/A'}</p>
                    </div>
                    <div class="bg-yellow-50 p-4 rounded-md">
                        <h4 class="font-medium text-yellow-800">Improvements Suggested</h4>
                        <p class="text-2xl font-bold text-yellow-600">${result.improvements || 0}</p>
                    </div>
                </div>
            </div>
        `;
        this.showResults();
    }

    showLoading() {
        document.getElementById('loading-indicator').classList.remove('hidden');
        document.getElementById('results-section').classList.add('hidden');
    }

    hideLoading() {
        document.getElementById('loading-indicator').classList.add('hidden');
    }

    showResults() {
        document.getElementById('results-section').classList.remove('hidden');
    }

    showError(message) {
        const resultsContent = document.getElementById('results-content');
        resultsContent.innerHTML = `
            <div class="bg-red-50 border border-red-200 rounded-md p-4">
                <h3 class="text-lg font-medium text-red-800">Error</h3>
                <p class="text-red-600">${message}</p>
            </div>
        `;
        this.showResults();
    }

    destroy() {
        // Cleanup event listeners if needed
    }
}