# Static Website on AWS

This project deploys a static website on AWS using Pulumi Infrastructure as Code.

## Architecture

- **S3 Bucket**: Hosts the static website files
- **CloudFront CDN**: Provides global content delivery with HTTPS support
- **Origin Access Control**: Secures S3 bucket access through CloudFront

## Prerequisites

1. **Pulumi Account**: Sign up at [pulumi.com](https://pulumi.com)
2. **AWS Credentials**: Configure AWS access using one of these methods:
   - AWS CLI: `aws configure`
   - Environment variables: `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY`
   - Pulumi ESC (recommended): Set up dynamic credentials with AWS OIDC

## Setup

1. Install dependencies:
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. Configure AWS region (optional, defaults to us-east-1):
   ```bash
   pulumi config set aws:region us-east-1
   ```

3. Preview the infrastructure:
   ```bash
   pulumi preview
   ```

4. Deploy the infrastructure:
   ```bash
   pulumi up
   ```

## Outputs

After deployment, you'll receive:
- `bucket_name`: The S3 bucket name
- `website_url`: Direct S3 website endpoint (HTTP only)
- `cloudfront_url`: CloudFront distribution URL (HTTPS enabled)

Access your website using the CloudFront URL for the best experience.

## GitHub Actions CI/CD

This project includes a GitHub Actions workflow that automatically:
- Runs `pulumi preview` on pull requests
- Runs `pulumi up` on pushes to the main branch

### Required GitHub Secrets

Add these secrets to your GitHub repository:
- `PULUMI_ACCESS_TOKEN`: Your Pulumi access token
- `AWS_ACCESS_KEY_ID`: Your AWS access key ID
- `AWS_SECRET_ACCESS_KEY`: Your AWS secret access key

## Customization

To update the website content:
1. Edit files in the `website/` directory
2. Commit and push changes
3. Run `pulumi up` or let GitHub Actions deploy automatically

## Clean Up

To destroy all resources:
```bash
pulumi destroy
```
