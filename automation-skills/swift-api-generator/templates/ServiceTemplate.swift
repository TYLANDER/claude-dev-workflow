//
//  {{ServiceName}}Service.swift
//  {{ProjectName}}
//
//  API service for {{ServiceName}} operations
//  Generated on {{Date}}
//

import Foundation
import Combine

/// Service protocol for {{ServiceName}} operations
protocol {{ServiceName}}ServiceProtocol {
    {{#Methods}}
    func {{methodName}}({{parameters}}) async throws -> {{returnType}}
    {{/Methods}}
}

/// Implementation of {{ServiceName}} service
@MainActor
final class {{ServiceName}}Service: ObservableObject, {{ServiceName}}ServiceProtocol {
    static let shared = {{ServiceName}}Service()
    
    // MARK: - Properties
    
    private let networkService: NetworkService
    private let cache: CacheManager<String, Codable>
    private let configuration: AppConfiguration
    private var cancellables = Set<AnyCancellable>()
    
    // MARK: - Published Properties
    
    @Published private(set) var isLoading = false
    @Published private(set) var error: Error?
    
    // MARK: - Initialization
    
    init(
        networkService: NetworkService = .shared,
        cache: CacheManager<String, Codable> = .shared,
        configuration: AppConfiguration = .shared
    ) {
        self.networkService = networkService
        self.cache = cache
        self.configuration = configuration
    }
    
    // MARK: - Public Methods
    
    {{#Methods}}
    /// {{summary}}
    /// - Parameters:
    {{#Parameters}}
    ///   - {{name}}: {{description}}
    {{/Parameters}}
    /// - Returns: {{returnDescription}}
    func {{methodName}}({{parameters}}) async throws -> {{returnType}} {
        isLoading = true
        defer { isLoading = false }
        
        // Check cache first
        {{#Cacheable}}
        let cacheKey = "{{cacheKeyPattern}}"
        if let cached = cache.get(cacheKey, as: {{returnType}}.self) {
            return cached
        }
        {{/Cacheable}}
        
        do {
            let request = NetworkRequest(
                path: "{{path}}",
                method: .{{method}},
                {{#HasBody}}
                body: try JSONEncoder().encode({{bodyParameter}}),
                {{/HasBody}}
                headers: [
                    "Content-Type": "application/json",
                    "Accept": "application/json"
                ]
            )
            
            let response: {{returnType}} = try await networkService.request(request)
            
            {{#Cacheable}}
            // Cache successful response
            cache.set(response, for: cacheKey, ttl: {{cacheTTL}})
            {{/Cacheable}}
            
            return response
            
        } catch {
            self.error = error
            
            // Log error for debugging
            #if DEBUG
            print("❌ {{ServiceName}}.{{methodName}} failed: \(error)")
            #endif
            
            throw error
        }
    }
    {{/Methods}}
    
    // MARK: - Private Methods
    
    private func clearCache() {
        cache.removeAll()
    }
    
    private func handleError(_ error: Error) {
        self.error = error
        
        // Handle specific errors
        if let networkError = error as? NetworkError {
            switch networkError {
            case .unauthorized:
                // Trigger re-authentication
                NotificationCenter.default.post(
                    name: .authenticationRequired,
                    object: nil
                )
            case .noInternet:
                // Show offline indicator
                OfflineManager.shared.setOffline(true)
            default:
                break
            }
        }
    }
}

// MARK: - Mock Service

#if DEBUG
/// Mock implementation for testing
final class Mock{{ServiceName}}Service: {{ServiceName}}ServiceProtocol {
    var delay: TimeInterval = 0.5
    var shouldFail = false
    var mockError: Error = NetworkError.unknown
    
    {{#Methods}}
    func {{methodName}}({{parameters}}) async throws -> {{returnType}} {
        try await Task.sleep(nanoseconds: UInt64(delay * 1_000_000_000))
        
        if shouldFail {
            throw mockError
        }
        
        {{#ReturnMock}}
        return {{mockReturnValue}}
        {{/ReturnMock}}
    }
    {{/Methods}}
}
#endif

// MARK: - Notification Names

extension Notification.Name {
    static let authenticationRequired = Notification.Name("authenticationRequired")
}
