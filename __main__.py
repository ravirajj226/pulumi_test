"""An AWS Python Pulumi program for static website hosting"""

import json
import pulumi
import pulumi_aws as aws

# Create an S3 bucket for static website hosting
bucket = aws.s3.Bucket("static-website-bucket")

# Configure website hosting for the bucket
website_configuration = aws.s3.BucketWebsiteConfigurationV2(
    "bucket-website-configuration",
    bucket=bucket.id,
    index_document=aws.s3.BucketWebsiteConfigurationV2IndexDocumentArgs(
        suffix="index.html",
    ),
    error_document=aws.s3.BucketWebsiteConfigurationV2ErrorDocumentArgs(
        key="error.html",
    ),
)

# Configure bucket ownership controls
ownership_controls = aws.s3.BucketOwnershipControls(
    "bucket-ownership-controls",
    bucket=bucket.id,
    rule=aws.s3.BucketOwnershipControlsRuleArgs(
        object_ownership="BucketOwnerPreferred",
    ),
)

# Disable block public access for the bucket (required for static website hosting)
public_access_block = aws.s3.BucketPublicAccessBlock(
    "bucket-public-access-block",
    bucket=bucket.id,
    block_public_acls=False,
    block_public_policy=False,
    ignore_public_acls=False,
    restrict_public_buckets=False,
)

# Create a bucket policy to allow public read access
bucket_policy = aws.s3.BucketPolicy(
    "bucket-policy",
    bucket=bucket.id,
    policy=bucket.arn.apply(
        lambda arn: json.dumps(
            {
                "Version": "2012-10-17",
                "Statement": [
                    {
                        "Effect": "Allow",
                        "Principal": "*",
                        "Action": "s3:GetObject",
                        "Resource": f"{arn}/*",
                    }
                ],
            }
        )
    ),
    opts=pulumi.ResourceOptions(depends_on=[public_access_block, ownership_controls]),
)

# Create Origin Access Control for CloudFront
oac = aws.cloudfront.OriginAccessControl(
    "cloudfront-oac",
    origin_access_control_origin_type="s3",
    signing_behavior="always",
    signing_protocol="sigv4",
)

# Create CloudFront distribution
cdn = aws.cloudfront.Distribution(
    "cdn",
    enabled=True,
    default_root_object="index.html",
    origins=[
        aws.cloudfront.DistributionOriginArgs(
            origin_id=bucket.arn,
            domain_name=bucket.bucket_regional_domain_name,
            origin_access_control_id=oac.id,
        )
    ],
    default_cache_behavior=aws.cloudfront.DistributionDefaultCacheBehaviorArgs(
        target_origin_id=bucket.arn,
        viewer_protocol_policy="redirect-to-https",
        allowed_methods=["GET", "HEAD", "OPTIONS"],
        cached_methods=["GET", "HEAD"],
        forwarded_values=aws.cloudfront.DistributionDefaultCacheBehaviorForwardedValuesArgs(
            query_string=False,
            cookies=aws.cloudfront.DistributionDefaultCacheBehaviorForwardedValuesCookiesArgs(
                forward="none",
            ),
        ),
        min_ttl=0,
        default_ttl=3600,
        max_ttl=86400,
    ),
    restrictions=aws.cloudfront.DistributionRestrictionsArgs(
        geo_restriction=aws.cloudfront.DistributionRestrictionsGeoRestrictionArgs(
            restriction_type="none",
        ),
    ),
    viewer_certificate=aws.cloudfront.DistributionViewerCertificateArgs(
        cloudfront_default_certificate=True,
    ),
    custom_error_responses=[
        aws.cloudfront.DistributionCustomErrorResponseArgs(
            error_code=404,
            response_code=404,
            response_page_path="/error.html",
        )
    ],
)

# Update bucket policy to allow CloudFront access
cloudfront_bucket_policy = aws.s3.BucketPolicy(
    "cloudfront-bucket-policy",
    bucket=bucket.id,
    policy=pulumi.Output.all(bucket.arn, cdn.arn).apply(
        lambda args: json.dumps(
            {
                "Version": "2012-10-17",
                "Statement": [
                    {
                        "Effect": "Allow",
                        "Principal": "*",
                        "Action": "s3:GetObject",
                        "Resource": f"{args[0]}/*",
                    },
                    {
                        "Effect": "Allow",
                        "Principal": {"Service": "cloudfront.amazonaws.com"},
                        "Action": "s3:GetObject",
                        "Resource": f"{args[0]}/*",
                        "Condition": {
                            "StringEquals": {"AWS:SourceArn": args[1]},
                        },
                    },
                ],
            }
        )
    ),
    opts=pulumi.ResourceOptions(
        depends_on=[public_access_block, ownership_controls, cdn]
    ),
)

# Upload website files to S3
index_html = aws.s3.BucketObject(
    "index.html",
    bucket=bucket.id,
    source=pulumi.FileAsset("website/index.html"),
    content_type="text/html",
    opts=pulumi.ResourceOptions(depends_on=[bucket_policy]),
)

error_html = aws.s3.BucketObject(
    "error.html",
    bucket=bucket.id,
    source=pulumi.FileAsset("website/error.html"),
    content_type="text/html",
    opts=pulumi.ResourceOptions(depends_on=[bucket_policy]),
)

# Export the bucket name, website endpoint, and CloudFront URL
pulumi.export("bucket_name", bucket.id)
pulumi.export(
    "website_url",
    website_configuration.website_endpoint.apply(lambda endpoint: f"http://{endpoint}"),
)
pulumi.export("cloudfront_url", cdn.domain_name.apply(lambda d: f"https://{d}"))
