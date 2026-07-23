param([string]$StackName = "aws-health-intelligence-final", [string]$Region = "ap-south-1")
aws cloudformation delete-stack --stack-name $StackName --region $Region
aws cloudformation wait stack-delete-complete --stack-name $StackName --region $Region
Write-Host "Stack deleted. Retained S3 evidence bucket may require separate cleanup after review."
