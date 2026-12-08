from aws_cdk import (
    Stack,
    aws_iam as iam,
    aws_cloudtrail as ct,
    aws_lambda as lm,
    aws_logs as logs
)
import aws_cdk as cdk
import os
from constructs import Construct as construct

class lm_func(construct):
    def __init__(self, scope: construct, id: str, identifier: str, **kwargs):
        super().__init__(scope, id, **kwargs)

        lm_context = dict(self.node.try_get_context("lambda_context"))
        lm_details = lm_context[identifier]

        lm_name = identifier+'-'+lm_details['name']
        timeout = lm_details['timeout']
        memory_size = lm_details['memory_size']
        ephemeral_storage_size = lm_details['ephemeral_storage_size']
        relative_code_path=lm_details['relative_code_path']
        handler=lm_details['handler']
        fun_name=lm_details['name']

        # Dedicated log group so that the role can be scoped to it instead of
        # using the AWS managed AWSLambdaBasicExecutionRole policy.
        self.log_group = logs.LogGroup(self, fun_name+'-logs',
                                       retention=logs.RetentionDays.ONE_MONTH,
                                       removal_policy=cdk.RemovalPolicy.DESTROY)

        self.lambda_role = iam.Role(self, id=fun_name+'-role',
                                assumed_by =iam.ServicePrincipal('lambda.amazonaws.com'))
        self.log_group.grant_write(self.lambda_role)

        self.lam_func = lm.Function(self, lm_name,
                              runtime=lm.Runtime.PYTHON_3_15,
                              handler=handler,
                              code=lm.Code.from_asset(os.path.join(os.path.dirname(__file__), relative_code_path)),
                              timeout=cdk.Duration.seconds(timeout),
                              memory_size=memory_size,
                              ephemeral_storage_size=cdk.Size.mebibytes(ephemeral_storage_size),
                              function_name=fun_name,
                              role=self.lambda_role,
                              log_group=self.log_group,
                              reserved_concurrent_executions=20
                              )
