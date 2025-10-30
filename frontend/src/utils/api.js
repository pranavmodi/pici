export class API {
    constructor() {
        this.baseURL = '/api/v1';
    }

    async request(endpoint, options = {}) {
        const url = `${this.baseURL}${endpoint}`;
        const config = {
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            },
            ...options
        };

        if (config.body && typeof config.body === 'object') {
            config.body = JSON.stringify(config.body);
        }

        try {
            const response = await fetch(url, config);

            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            const contentType = response.headers.get('content-type');
            if (contentType && contentType.includes('application/json')) {
                return await response.json();
            }

            return await response.text();
        } catch (error) {
            console.error('API request failed:', error);
            throw error;
        }
    }

    // Firm endpoints
    async createFirm(firmData) {
        return this.request('/firms/', {
            method: 'POST',
            body: firmData
        });
    }

    async getFirm(firmId) {
        return this.request(`/firms/${firmId}`);
    }

    async listFirms(skip = 0, limit = 100) {
        return this.request(`/firms/?skip=${skip}&limit=${limit}`);
    }

    // Competitor endpoints
    async analyzeCompetitors(firmId) {
        return this.request('/competitors/analyze', {
            method: 'POST',
            body: { firm_id: firmId }
        });
    }

    async getCompetitors(firmId) {
        return this.request(`/competitors/${firmId}`);
    }

    async getCompetitorAnalysis(firmId, analysisId) {
        return this.request(`/competitors/${firmId}/analysis/${analysisId}`);
    }

    // Analysis endpoints
    async analyzeChatGPTRankings(firmId, searchQueries) {
        return this.request('/analysis/rankings', {
            method: 'POST',
            body: {
                firm_id: firmId,
                search_queries: searchQueries
            }
        });
    }

    async getRankingAnalysis(analysisId) {
        return this.request(`/analysis/rankings/${analysisId}`);
    }

    async analyzeWebsite(firmId, websiteUrl) {
        return this.request('/analysis/website', {
            method: 'POST',
            body: {
                firm_id: firmId,
                website_url: websiteUrl
            }
        });
    }

    // Recommendation endpoints
    async generateRecommendations(firmId, analysisType = 'competitor') {
        return this.request('/recommendations/', {
            method: 'POST',
            body: {
                firm_id: firmId,
                analysis_type: analysisType
            }
        });
    }

    async getRecommendations(recommendationId) {
        return this.request(`/recommendations/${recommendationId}`);
    }

    async getFirmRecommendations(firmId) {
        return this.request(`/recommendations/firm/${firmId}`);
    }
}