# Workforce access from Microsoft Entra ID to AWS

**Architecture decision record.** A platform team needs temporary AWS account access for engineers and incident responders. Entra ID authenticates the workforce. AWS IAM Identity Center maps a synchronized identity or group to a permission set in a specific account. A cloud role session has its own lifetime.

| Decision | Proposed control | Acceptance case |
| --- | --- | --- |
| Onboard a responder | Provision the account and group through SCIM. Configure SAML single sign-on separately. Assign the responder group only to required accounts and permission sets. | An enrolled responder can select the investigation role in the designated account. A new user without an assignment sees no such role. |
| Authenticate privileged users | Apply Conditional Access and the intended authentication strength at Entra sign-in. Keep routine investigation read-only, with a separate time-limited elevation path for containment. | Standard access can read evidence. A containment action requires the elevated grant and creates a separate audit record. |
| Remove access | Revoke future access and consider already-issued AWS role sessions independently. Record session durations and the emergency revocation procedure. | After offboarding, verify a new login fails and check whether any previously issued session still has access. |
| Investigate activity | Correlate Entra sign-in evidence, AWS account assignment, and the role session in CloudTrail. | An investigator can reconstruct which identity obtained which role, in which account, at what time. |

[Access review matrix](access-review.csv) contains five synthetic acceptance cases. Record the actual Entra sign-in, assignment propagation time, AWS session issue time and expiry when validating the design in a tenant. The CSV describes expected observations.

**References** · [IAM Identity Center authentication sessions](https://docs.aws.amazon.com/singlesignon/latest/userguide/authconcept.html) · [Permission set properties](https://docs.aws.amazon.com/singlesignon/latest/userguide/permproperties.html)

## Review packet

[Permission-set inline policy](permission-set-policy.json) allows an investigator to read a known object under a single S3 evidence prefix in the test configuration. It grants no listing or write permissions. Bucket, KMS, and organization policies must be evaluated independently in a real account.

[Timestamped synthetic observations](fixtures/access-observations.json) illustrate all five cases in the matrix. New sign-in, new role assignment, and already-issued sessions are distinct observations. Run `python -m unittest discover -v` to check the fixture coverage and example policy. For a tenant review, capture observed UTC time, Entra sign-in event reference, account assignment, active session expiry or revocation evidence, and reviewer outcome. The fixture does not establish a live revocation time.
