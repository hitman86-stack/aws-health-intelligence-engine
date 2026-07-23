param([string]$StackName = "aws-health-intelligence-final", [string]$Region = "ap-south-1")
$fn = aws cloudformation describe-stacks --stack-name $StackName --region $Region --query "Stacks[0].Outputs[?OutputKey=='ProcessorFunctionName'].OutputValue" --output text
aws logs tail "/aws/lambda/$fn" --since 10m --region $Region --format short
