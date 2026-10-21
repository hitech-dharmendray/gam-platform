param location string = resourceGroup().location
param environmentName string
param containerImage string
param approvalThreshold int = 500

resource logs 'Microsoft.OperationalInsights/workspaces@2023-09-01' = {
  name: 'log-${environmentName}'
  location: location
  properties: { retentionInDays: 30 }
}

resource env 'Microsoft.App/managedEnvironments@2023-05-01' = {
  name: 'cae-${environmentName}'
  location: location
  properties: { appLogsConfiguration: { destination: 'log-analytics', logAnalyticsConfiguration: { customerId: logs.properties.customerId, sharedKey: logs.listKeys().primarySharedKey } } }
}

resource app 'Microsoft.App/containerApps@2023-05-01' = {
  name: 'ca-governable-agents-${environmentName}'
  location: location
  identity: { type: 'SystemAssigned' }
  properties: {
    managedEnvironmentId: env.id
    configuration: {
      ingress: { external: false, targetPort: 8000, transport: 'auto' }
      secrets: []
    }
    template: {
      containers: [{
        name: 'api'
        image: containerImage
        env: [{ name: 'APP_ENV', value: environmentName }, { name: 'APPROVAL_THRESHOLD', value: string(approvalThreshold) }]
        resources: { cpu: json('1.0'), memory: '2Gi' }
        probes: [
          { type: 'Liveness', httpGet: { path: '/health/live', port: 8000 }, initialDelaySeconds: 10, periodSeconds: 30 },
          { type: 'Readiness', httpGet: { path: '/health/ready', port: 8000 }, initialDelaySeconds: 5, periodSeconds: 15 }
        ]
      }]
      scale: { minReplicas: 1, maxReplicas: 10, rules: [{ name: 'http', http: { metadata: { concurrentRequests: '50' } } }] }
    }
  }
}
output containerAppName string = app.name
output principalId string = app.identity.principalId
