# -*- coding: utf-8 -*-
"""工具函数模块

提供超时控制、重试机制、消息格式化等通用工具。
"""

from .timeout_utils import (
    run_with_timeout,
    timeout_decorator,
    TimeoutContext,
    SafeOperationExecutor,
    DEFAULT_TIMEOUT
)

from .retry_utils import (
    retry_sync,
    retry_async,
    RetryError,
    OperationResult,
    HealthChecker,
    measure_time
)

from .message_utils import (
    MessageFormatter,
    MessageType,
    ErrorSuggestions,
    ResultFormatter
)

__all__ = [
    # 超时工具
    'run_with_timeout',
    'timeout_decorator', 
    'TimeoutContext',
    'SafeOperationExecutor',
    'DEFAULT_TIMEOUT',
    # 重试工具
    'retry_sync',
    'retry_async',
    'RetryError',
    'OperationResult',
    'HealthChecker',
    'measure_time',
    # 消息工具
    'MessageFormatter',
    'MessageType',
    'ErrorSuggestions',
    'ResultFormatter'
]