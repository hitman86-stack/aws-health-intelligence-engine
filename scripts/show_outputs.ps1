param([string]$StackName = "aws-health-intelligence-final", [string]$Region = "ap-south-1")
aws cloudformation describe-stacks --stack-name $StackName --region $Region --query "Stacks[0].Outputs" --output table
