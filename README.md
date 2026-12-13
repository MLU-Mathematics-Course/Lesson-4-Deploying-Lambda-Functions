# Lescat > README.md <<'EOF'
# Event-Driven Conversation Analysis with AWS Lambda and Amazon Bedrock

## Project Overview

This project implements a serverless, event-driven conversation
analysis pipeline using AWS Lambda, Amazon S3, Amazon Bedrock,
and Amazon CloudWatch.

The application processes Amazon Transcribe-compatible JSON
files, extracts speaker-labeled conversations, renders a
structured Jinja2 prompt, and invokes Amazon Nova Lite through
the Amazon Bedrock Converse API.

The resulting conversation analysis is validated and stored
as structured JSON in Amazon S3.

This project was developed as part of the MLU AWS Bedrock
course, Lesson 4: Deploying AWS Lambda Functions.

## Objectives

- Deploy a serverless Python application using AWS Lambda.
- Configure an IAM execution role using AWS CloudFormation.
- Build and publish a Python-compatible Lambda dependency layer.
- Implement event-driven processing using Amazon S3.
- Integrate Amazon Bedrock using the Converse API.
- Generate and validate structured conversation analysis.
- Monitor application execution using Amazon CloudWatch.
- Maintain reproducible source code using Git and GitHub.

## System Architecture

```mermaid
flowchart TD
    A[Amazon Transcribe-compatible JSON] --> B[Amazon S3 Input]
    B --> C[S3 ObjectCreated Event]
    C --> D[AWS Lambda]
    E[Jinja2 Lambda Layer] --> D
    F[IAM Execution Role] --> D
    D --> G[Transcript Extraction]
    G --> H[Jinja2 Prompt Rendering]
    H --> I[Amazon Bedrock - Nova Lite]
    I --> J[JSON Response Validation]
    J --> K[Amazon S3 Analysis Results]
    D --> L[Amazon CloudWatch Logs]
```

## Technology Stack

| Technology | Purpose |
|---|---|
| AWS Lambda | Serverless application execution |
| Amazon S3 | Transcript and analysis storage |
| Amazon Bedrock | Generative AI inference |
| Amazon Nova Lite | Conversation analysis model |
| Amazon Bedrock Converse API | Model invocation |
| AWS IAM | Access and execution permissions |
| AWS CloudFormation | IAM infrastructure provisioning |
| Amazon CloudWatch | Logging and monitoring |
| Amazon SageMaker | Development and local testing |
| Python 3.13 | Application runtime |
| Boto3 | AWS SDK for Python |
| Jinja2 3.1.6 | Prompt templating |
| MarkupSafe 3.0.4 | Jinja2 dependency |
| Git and GitHub | Version control |

## Repository Structure

```text
Lesson-4-Deploying-Lambda-Functions/
├── .gitignore
├── LICENSE
├── README.md
├── requirements.txt
├── infrastructure/
│   └── dlai_lambda_role_four.yaml
├── layers/
│   └── Generated dependency packages
├── scripts/
│   ├── configure_trigger.py
│   ├── deploy_lambda.py
│   ├── test_pipeline.py
│   └── view_logs.py
├── src/
│   ├── lambda_function.py
│   └── prompt_template.txt
└── tests/
    └── demo-transcript.json
```

Generated ZIP packages and build artifacts are excluded from
version control.

The deployment, trigger configuration, and log viewing scripts
are reserved for future automation. The current deployment
was completed through the AWS Management Console.

## AWS Configuration

| Resource | Configuration |
|---|---|
| AWS Region | us-west-2 |
| Lambda Function | LambdaFunctionSummarize |
| Runtime | Python 3.13 |
| Architecture | x86_64 |
| Memory | 256 MB |
| Timeout | 60 seconds |
| Handler | lambda_function.lambda_handler |
| Execution Role | LambdaRoleDLAICourse |
| CloudFormation Stack | lesson4-lambda-iam-role |
| Lambda Layer | lesson4-jinja2-python313 |
| Layer Version | 1 |
| Bedrock Model | amazon.nova-lite-v1:0 |
| Input Prefix | transcripts/ |
| Input Suffix | -transcript.json |
| Output Prefix | results/ |

## Application Workflow

1. A transcript JSON file is uploaded to Amazon S3.
2. An S3 ObjectCreated event invokes AWS Lambda.
3. Lambda retrieves the transcript from S3.
4. Speaker-labeled conversation text is extracted.
5. Jinja2 renders the conversation analysis prompt.
6. Amazon Bedrock processes the prompt using Nova Lite.
7. The application validates the model's JSON response.
8. The analysis is written to Amazon S3.
9. Execution information is recorded in CloudWatch.

## Conversation Analysis

The application generates five structured analysis fields:

- Summary
- Customer sentiment
- Customer issues or concerns
- Conversation topics
- Resolution status

Supported sentiment values:

- positive
- neutral
- negative
- mixed
- unknown

Supported resolution values:

- resolved
- unresolved
- unknown

The application validates required fields, data types, and
supported classification values before storing the results.

## Installation and Local Development

Clone the repository:

```bash
git clone https://github.com/MLU-Mathematics-Course/Lesson-4-Deploying-Lambda-Functions.git

cd Lesson-4-Deploying-Lambda-Functions
```

Verify the development environment:

```bash
python3 --version
aws --version
aws sts get-caller-identity
```

Install the Python dependencies:

```bash
python3 -m pip install -r requirements.txt
```

AWS credentials and permission to invoke the configured
Bedrock model are required for live inference testing.

## Build the Lambda Dependency Layer

Create the Lambda-compatible dependency directory:

```bash
mkdir -p build/lambda-layer/python
mkdir -p layers
```

Install the dependencies for Python 3.13 and x86_64:

```bash
python3 -m pip install \
  --platform manylinux2014_x86_64 \
  --implementation cp \
  --python-version 3.13 \
  --only-binary=:all: \
  --target build/lambda-layer/python \
  Jinja2==3.1.6 \
  MarkupSafe==3.0.4
```

Remove generated Python cache directories:

```bash
find build/lambda-layer/python \
  -type d -name '__pycache__' \
  -prune -exec rm -rf {} +
```

Create the dependency ZIP:

```bash
cd build/lambda-layer

python3 -m zipfile -c \
  ../../layers/jinja2-python313-x86_64.zip \
  python/

cd ../..
```

Validate the ZIP:

```bash
python3 -m zipfile -t \
  layers/jinja2-python313-x86_64.zip
```

The archive must contain a top-level python/ directory.

Publish the layer through the AWS Lambda console using
Python 3.13 and x86_64 compatibility settings.

## Infrastructure Deployment

The CloudFormation template is located at:

```text
infrastructure/dlai_lambda_role_four.yaml
```

Validate the template:

```bash
aws cloudformation validate-template \
  --template-body file://infrastructure/dlai_lambda_role_four.yaml \
  --region us-west-2 \
  --no-cli-pager
```

Deploy the template using an authorized AWS identity through
CloudFormation.

The template provisions the Lambda execution role and its
associated permissions policy.

The deployment requires acknowledgment of named IAM resources.

## Build the Lambda Deployment Package

```bash
mkdir -p build

cd src

python3 -m zipfile -c \
  ../build/lambda-function.zip \
  lambda_function.py \
  prompt_template.txt

cd ..
```

Validate the deployment package:

```bash
python3 -m zipfile -l build/lambda-function.zip

python3 -m zipfile -t build/lambda-function.zip
```

The application ZIP contains:

- lambda_function.py
- prompt_template.txt

Jinja2 and MarkupSafe are supplied separately through the
published Lambda layer.

## Deploy the Lambda Function

Using the AWS Lambda console:

1. Create LambdaFunctionSummarize.
2. Select Python 3.13 and x86_64.
3. Assign the existing LambdaRoleDLAICourse execution role.
4. Upload build/lambda-function.zip.
5. Attach the published Jinja2 dependency layer.
6. Configure 256 MB memory.
7. Configure a 60-second timeout.
8. Verify the lambda_function.lambda_handler handler.

The application uses the AWS_REGION environment variable
provided by Lambda.

The MODEL_ID environment variable can optionally override
the default Amazon Nova Lite model.

## Configure the S3 Event Trigger

Create an S3 trigger with the following configuration:

| Setting | Value |
|---|---|
| Event Type | All object create events |
| Prefix | transcripts/ |
| Suffix | -transcript.json |

The prefix and suffix filters prevent generated analysis
files from matching the input event notification.

## Testing

### Local Pipeline Test

The local test uses a synthetic hotel reservation transcript.

Execute:

```bash
PYTHONPATH="$PWD/build/lambda-layer/python" \
python3 scripts/test_pipeline.py
```

The test verifies transcript extraction, prompt rendering,
live Bedrock inference, and structured JSON response handling.

Expected final message:

```text
=== PIPELINE TEST PASSED ===
```

### Manual Lambda Test

Upload the sample transcript to the configured S3 bucket
under transcripts/demo-transcript.json.

Create a Lambda test event using the following structure.
Replace YOUR_BUCKET_NAME with the deployment bucket name.

```json
{
  "Records": [
    {
      "eventSource": "aws:s3",
      "awsRegion": "us-west-2",
      "eventName": "ObjectCreated:Put",
      "s3": {
        "bucket": {
          "name": "YOUR_BUCKET_NAME"
        },
        "object": {
          "key": "transcripts/demo-transcript.json"
        }
      }
    }
  ]
}
```

Expected Lambda response:

```json
{
  "statusCode": 200,
  "processed": [
    "results/transcripts/demo-analysis.json"
  ]
}
```

### Automated S3 Event Test

Upload a second copy of the transcript as:

```text
transcripts/demo-auto-transcript.json
```

The expected output is:

```text
results/transcripts/demo-auto-analysis.json
```

Both the manual and automated test output objects were
observed in Amazon S3.

## Sample Analysis Output

The following JSON was retrieved from the deployed
application's manual test output:

```json
{
  "summary": "A customer successfully reserved a hotel room at a rate of $150 per night.",
  "sentiment": "positive",
  "issues": [],
  "topics": [
    "Reservations",
    "Charges"
  ],
  "resolution_status": "resolved"
}
```

## Test Results

| Test | Result |
|---|---|
| JSON transcript validation | Passed |
| Speaker-labeled transcript extraction | Passed |
| Jinja2 prompt rendering | Passed |
| Bedrock model invocation | Passed |
| Structured JSON validation | Passed |
| Lambda dependency initialization | Passed |
| Lambda execution role | Passed |
| S3 transcript retrieval | Passed |
| S3 analysis storage | Passed |
| Manual Lambda execution | Passed |
| Automated test output creation | Passed |
| CloudWatch logging | Passed |

## Performance Observations

The following metrics were recorded during a successful
manual Lambda invocation.

| Metric | Observed Value |
|---|---|
| Execution Duration | 677.92 ms |
| Cold Start Initialization | 651.56 ms |
| Billed Duration | 1330 ms |
| Allocated Memory | 256 MB |
| Maximum Memory Used | 97 MB |
| Memory Utilization | 37.9% |
| Analysis Output Size | 224 bytes |

These values represent a single test invocation and are
not a comprehensive performance benchmark.

## Logging and Monitoring

Lambda execution logs are available in the CloudWatch
log group:

```text
/aws/lambda/LambdaFunctionSummarize
```

Example successful execution messages:

```text
Processing transcript: transcripts/demo-transcript.json
Analysis saved to: results/transcripts/demo-analysis.json
```

The application records processing events, output locations,
and exceptions.

## Security Considerations

- AWS credentials are not hardcoded in the application.
- Lambda uses an IAM execution role.
- Generated deployment packages are excluded from Git.
- S3 trigger filters prevent recursive processing of results.
- Transcript content is treated as data rather than instructions.
- Model output is validated before storage.
- Full transcript content is not explicitly logged by the application.
- Synthetic customer conversation data is used for testing.

The course-provided IAM policy contains broad resource
permissions. A production deployment should restrict access
to the required S3 resources, Bedrock model, and log groups.

Prompt instructions reduce prompt-injection risk but do not
guarantee protection against adversarial input.

## Deployment Challenges and Resolutions

### Retired Bedrock Model

The original course implementation referenced Amazon Titan
Text Express.

The model was unavailable during deployment and was replaced
with Amazon Nova Lite.

The application was updated to use the Bedrock Converse API.

### Legacy Dependency Layer

The original course dependency package was not structured
for the selected Python 3.13 Lambda runtime.

A new dependency layer was built using compatible Jinja2
and MarkupSafe packages.

### SageMaker IAM Restrictions

The SageMaker execution role did not have sufficient
permissions for several deployment and inspection operations,
including:

- CloudFormation stack inspection
- Lambda layer publication
- Lambda function configuration inspection
- S3 object upload and retrieval

These operations were completed through the authorized
AWS Management Console where permitted.

The SageMaker execution role was not expanded to bypass
these restrictions.

The deployed Lambda execution role successfully performed
the required S3 and Bedrock operations.

## Improvements Over the Course Implementation

| Course Implementation | Updated Implementation |
|---|---|
| Titan Text Express | Amazon Nova Lite |
| InvokeModel API | Converse API |
| Legacy dependency package | Python 3.13 compatible layer |
| Fixed output filename | Source-specific JSON output |
| Basic conversation classification | Five-field structured analysis |
| Basic response processing | JSON schema-style validation |
| Broad JSON event filtering | Prefix and suffix filtering |
| Notebook-oriented development | Organized GitHub repository |
| Manual testing | Reusable local pipeline test |

## Limitations and Future Enhancements

Potential future improvements include:

- Least-privilege IAM policies.
- Automated infrastructure and application deployment.
- Unit tests with mocked AWS services.
- Automated regression testing.
- Idempotency and duplicate-event handling.
- Dead-letter queues and failure notifications.
- Versioned analysis results.
- CloudWatch alarms and operational dashboards.
- Additional conversation classification categories.
- Bedrock Guardrails and stronger input validation.

S3 event notifications can be delivered more than once.
The current application uses deterministic output keys,
so reprocessing the same transcript overwrites its previous
analysis.

The current implementation is intended as an educational
serverless AI application rather than a production-ready
customer data processing system.

## Project Status

The serverless conversation analysis application has been
implemented, deployed, and tested.

Successful local inference, manual Lambda execution, S3
analysis storage, and automated test output creation have
been demonstrated.

## License

See the LICENSE file for licensing information.

## Acknowledgments

Developed as part of the MLU AWS Bedrock course,
Lesson 4: Deploying AWS Lambda Functions.

EOFson-4-Deploying-Lambda-Functions