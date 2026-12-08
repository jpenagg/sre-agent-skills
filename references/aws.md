# AWS Read-Only Command Reference

Load only when AWS is in scope and `aws` CLI (or equivalent AWS connector) is present. Verify installed CLI versions, profiles, regions, and response fields before filtering. Always confirm identity first with `aws sts get-caller-identity`.

## Network & Security Exposure (`harden`, `prr`)

```bash
# Security groups open to 0.0.0.0/0 or ::/0
aws ec2 describe-security-groups --query "SecurityGroups[?IpPermissions[?IpRanges[?CidrIp=='0.0.0.0/0'] || Ipv6Ranges[?CidrIpv6=='::/0']]].{id:GroupId,name:GroupName,vpc:VpcId,perms:IpPermissions}"

# Verify whether a security group is actually attached and has a public IP
aws ec2 describe-network-interfaces --filters Name=group-id,Values=<sg> \
  --query 'NetworkInterfaces[].{eni:NetworkInterfaceId,desc:Description,pub:Association.PublicIp}'

# Account-level S3 public access block, public snapshots/AMIs, and EKS API exposure
aws s3control get-public-access-block --account-id <id>
aws ec2 describe-snapshots --owner-ids self --restorable-by-user-ids all
aws ec2 describe-images --owners self --filters Name=is-public,Values=true
aws rds describe-db-snapshot-attributes --db-snapshot-identifier <id>
aws eks describe-cluster --name <cluster> --query 'cluster.resourcesVpcConfig'
```

## Identity, Encryption, Logging & Host Config (`harden`, `prr`)

```bash
# Existing credential report (read-only; generating a fresh report is a separate write operation)
aws iam get-credential-report
aws accessanalyzer list-analyzers
aws ec2 get-ebs-encryption-by-default
aws cloudtrail describe-trails
aws cloudtrail get-trail-status --name <trail>

# IMDSv1 check (HttpTokens=='optional' allows IMDSv1)
aws ec2 describe-instances \
  --query 'Reservations[].Instances[].{id:InstanceId,tokens:MetadataOptions.HttpTokens,hop:MetadataOptions.HttpPutResponseHopLimit}'

# RDS durability & configuration
aws rds describe-db-instances --db-instance-identifier <id> \
  --query 'DBInstances[].{multiAZ:MultiAZ,backupRetention:BackupRetentionPeriod,deletionProtection:DeletionProtection,storageEncrypted:StorageEncrypted,autoMinorUpgrade:AutoMinorVersionUpgrade}'

# SSM patch compliance summaries
aws ssm list-compliance-summaries
```

## Inventory, Specs, Pricing, Commitments & Recommenders (`right-size`)

```bash
# Running fleet inventory
aws ec2 describe-instances --filters Name=instance-state-name,Values=running \
  --query 'Reservations[].Instances[].{id:InstanceId,type:InstanceType,az:Placement.AvailabilityZone,asg:Tags[?Key==`aws:autoscaling:groupName`]|[0].Value,name:Tags[?Key==`Name`]|[0].Value}'
aws autoscaling describe-auto-scaling-groups \
  --query 'AutoScalingGroups[].{name:AutoScalingGroupName,min:MinSize,max:MaxSize,desired:DesiredCapacity,lt:MixedInstancesPolicy||LaunchTemplate}'
aws rds describe-db-instances \
  --query 'DBInstances[].{id:DBInstanceIdentifier,class:DBInstanceClass,engine:Engine,ver:EngineVersion,multiAZ:MultiAZ,cluster:DBClusterIdentifier,replicaOf:ReadReplicaSourceDBInstanceIdentifier,storage:StorageType,iops:Iops}'
aws elasticache describe-replication-groups \
  --query 'ReplicationGroups[].{id:ReplicationGroupId,node:CacheNodeType,members:length(MemberClusters),clusterMode:ClusterEnabled}'

# Verify candidate specs & AZ/engine availability
aws ec2 describe-instance-types --instance-types <t1> <t2> \
  --query 'InstanceTypes[].{t:InstanceType,vcpu:VCpuInfo.DefaultVCpus,memMiB:MemoryInfo.SizeInMiB,net:NetworkInfo.NetworkPerformance,arch:ProcessorInfo.SupportedArchitectures,burst:BurstablePerformanceSupported}'
aws ec2 describe-instance-type-offerings --location-type availability-zone \
  --filters Name=instance-type,Values=<t> --region <r>
aws rds describe-orderable-db-instance-options --engine <engine> --engine-version <ver> \
  --db-instance-class <class> --query 'OrderableDBInstanceOptions[].{az:AvailabilityZones[].Name,multiAZ:MultiAZCapable,storage:StorageType}'

# On-demand pricing (discover supported pricing API region for partition)
aws pricing get-products --region <pricing-api-region> --service-code AmazonEC2 --filters \
  Type=TERM_MATCH,Field=instanceType,Value=<t> Type=TERM_MATCH,Field=regionCode,Value=<r> \
  Type=TERM_MATCH,Field=operatingSystem,Value=Linux Type=TERM_MATCH,Field=tenancy,Value=Shared \
  Type=TERM_MATCH,Field=preInstalledSw,Value=NA Type=TERM_MATCH,Field=capacitystatus,Value=Used

# Native recommenders & commitment coverage
aws compute-optimizer get-enrollment-status
aws compute-optimizer get-ec2-instance-recommendations --instance-arns <arn>
aws ce get-reservation-coverage --time-period Start=<YYYY-MM-DD>,End=<YYYY-MM-DD>
aws ce get-savings-plans-coverage --time-period Start=<YYYY-MM-DD>,End=<YYYY-MM-DD>
```

## Audit Logs, Maintenance & Alarms (`drift`, `oncall-handoff`, `alert-audit`)

```bash
# CloudTrail origin lookup
aws cloudtrail lookup-events --lookup-attributes AttributeKey=ResourceName,AttributeValue=<id>

# Existing CloudFormation drift (read-only; detect-stack-drift initiates an async job)
aws cloudformation describe-stack-resource-drifts --stack-name <name>

# Upcoming maintenance & health events
aws rds describe-pending-maintenance-actions
aws health describe-events --filter eventStatusCodes=upcoming,open

# CloudWatch alarms & state history
aws cloudwatch describe-alarms \
  --query 'MetricAlarms[].{name:AlarmName,state:StateValue,enabled:ActionsEnabled,alarm:AlarmActions,ok:OKActions,missing:TreatMissingData,periods:EvaluationPeriods,threshold:Threshold}'
aws cloudwatch describe-alarm-history --alarm-name <name> --history-item-type StateUpdate \
  --start-date <t0> --end-date <t1> --query 'AlarmHistoryItems[].{t:Timestamp,s:HistorySummary}'
```
