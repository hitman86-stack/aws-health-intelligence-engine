param(
    [string]$StackName = "aws-health-intelligence-final",
    [string]$Region = "ap-south-1",
    [Parameter(Mandatory=$true)][string]$SenderEmail,
    [Parameter(Mandatory=$true)][string]$NotificationEmail,
    [string]$FreshserviceSupportEmail = "",
    [string]$BedrockRegion = "us-east-1",
    [string]$BedrockModelId = "amazon.nova-micro-v1:0"
)

$ErrorActionPreference = "Stop"

sam validate --template-file ".\template.yaml" --lint
sam build --template-file ".\template.yaml"

$params = @(
    "ParameterKey=ProjectName,ParameterValue=$StackName"
    "ParameterKey=SenderEmail,ParameterValue=$SenderEmail"
    "ParameterKey=NotificationEmail,ParameterValue=$NotificationEmail"
    "ParameterKey=FreshserviceSupportEmail,ParameterValue=$FreshserviceSupportEmail"
    "ParameterKey=BedrockRegion,ParameterValue=$BedrockRegion"
    "ParameterKey=BedrockModelId,ParameterValue=$BedrockModelId"
    "ParameterKey=ReportRetentionDays,ParameterValue=30"
)

sam deploy `
  --template-file ".\.aws-sam\build\template.yaml" `
  --stack-name $StackName `
  --region $Region `
  --resolve-s3 `
  --capabilities CAPABILITY_IAM `
  --no-confirm-changeset `
  --no-fail-on-empty-changeset `
  --parameter-overrides $params
