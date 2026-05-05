from typing import Generic, Optional, TypeVar
from pydantic.generics import GenericModel

T = TypeVar("T")

class ApiResponse(GenericModel, Generic[T]):
    code: int
    message: str
    data: Optional[T] = None

class Result:
    # 默认成功状态码和消息
    SUCCESS_CODE = 200
    SUCCESS_MSG = "操作成功"

    # 默认错误状态码和消息
    FAILURE_CODE = 400
    FAILURE_MSG = "操作失败"

    @classmethod
    def success(cls, data=None, message=SUCCESS_MSG, code=SUCCESS_CODE):
        """成功响应
        :param data: 返回数据
        :param message: 提示消息
        :param code: 业务状态码
        :param http_status: HTTP状态码
        """
        return cls._make_response(
            code=code,
            message=message,
            data=data,
        )

    @classmethod
    def failure(cls, data=None, message=FAILURE_MSG, code=FAILURE_CODE):
        """错误响应
        :param message: 错误信息
        :param code: 业务错误码
        :param http_status: HTTP状态码
        :param data: 附加错误数据
        """
        return cls._make_response(
            code=code,
            message=message,
            data=data,
        )

    @classmethod
    def _make_response(cls, code, message, data):
        """构造标准化响应"""
        return ApiResponse(
            code=code,
            message=message,
            data=data,
        )
