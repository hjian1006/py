from models.user import UserModel, DingdingUserModel, DepartmentModel
from . import BaseRepo
from sqlalchemy import select, delete
from typing import Sequence


class UserRepo(BaseRepo):
    """
    用户仓库类
    负责 UserModel 以及相关关联模型（如 DingdingUserModel）的数据库操作
    """

    async def create_user(self, user_data: dict) -> UserModel:
        """
        创建用户

        :param user_data: 用户数据字典（字段需与 UserModel 对应）
        :return: 创建的 UserModel 实例（未提交）
        """
        user = UserModel(**user_data)
        self.session.add(user)
        return user

    async def get_by_id(self, user_id: str) -> UserModel | None:
        """
        根据用户ID获取用户

        :param user_id: 用户ID
        :return: UserModel 或 None
        """
        user = await self.session.scalar(
            select(UserModel).where(UserModel.id == user_id)
        )
        return user

    async def get_by_email(self, email: str) -> UserModel | None:
        """
        根据邮箱获取用户

        :param email: 用户邮箱
        :return: UserModel 或 None
        """
        user = await self.session.scalar(
            select(UserModel).where(UserModel.email == email)
        )
        return user

    async def get_user_list(
        self,
        page: int = 1,
        size: int = 10,
        department_id: str | None = None
    ) -> Sequence[UserModel] | None:
        """
        获取用户列表（分页 + 可按部门筛选）

        :param page: 页码（从1开始）
        :param size: 每页数量
        :param department_id: 部门ID（可选）
        :return: 用户列表
        """
        stmt = select(UserModel)

        # 如果指定部门，则添加筛选条件
        if department_id:
            stmt = stmt.where(UserModel.department_id == department_id)

        # 分页参数
        limit = size
        offset = (page - 1) * size

        # 排序：按创建时间倒序
        stmt = stmt.limit(limit).offset(offset).order_by(
            UserModel.created_at.desc()
        )

        # ⚠️ 注意：这里应该用 scalars 而不是 scalar
        users = await self.session.scalars(stmt)

        return users.all()

    async def set_dingding_user(
        self,
        user_id: str,
        dingding_user_data: dict
    ) -> DingdingUserModel:
        """
        绑定或更新钉钉用户信息

        :param user_id: 用户ID
        :param dingding_user_data: 钉钉用户数据
        :return: DingdingUserModel
        """

        # 检查用户是否存在
        user = await self.get_by_id(user_id)
        if not user:
            raise ValueError("设置钉钉的用户不存在！")

        # 查询是否已有钉钉用户信息
        dingding_user = await self.session.scalar(
            select(DingdingUserModel).where(
                DingdingUserModel.user_id == user_id
            )
        )

        if dingding_user:
            # 已存在：更新字段
            # ⚠️ 原代码错误：dingding_user.items() 不可用
            for key, value in dingding_user_data.items():
                setattr(dingding_user, key, value)
        else:
            # 不存在：创建新记录
            dingding_user = DingdingUserModel(
                **dingding_user_data,
                user_id=user_id
            )
            self.session.add(dingding_user)

        return dingding_user


class DepartmentRepo(BaseRepo):
    """
    部门仓库类
    负责 DepartmentModel 的数据库操作
    """

    async def create_department(self, department_data: dict) -> DepartmentModel:
        """
        创建部门

        :param department_data: 部门数据字典
        :return: DepartmentModel 实例（未提交）
        """
        department = DepartmentModel(**department_data)
        self.session.add(department)
        return department

    async def get_by_id(self, department_id: str) -> DepartmentModel | None:
        """
        根据ID获取部门

        :param department_id: 部门ID
        :return: DepartmentModel 或 None
        """
        department = await self.session.scalar(
            select(DepartmentModel).where(
                DepartmentModel.id == department_id
            )
        )
        return department

    async def get_by_name(self, department_name: str) -> DepartmentModel | None:
        """
        根据部门名称获取部门

        :param department_name: 部门名称
        :return: DepartmentModel 或 None
        """
        department = await self.session.scalar(
            select(DepartmentModel).where(
                DepartmentModel.name == department_name
            )
        )
        return department

    async def get_department_list(self):
        """
        获取所有部门列表

        :return: 部门列表
        """
        departments = await self.session.scalars(
            select(DepartmentModel)
        )
        return departments.all()

    async def delete_department(self, department_id: str):
        """
        删除部门

        :param department_id: 部门ID
        """
        await self.session.execute(
            delete(DepartmentModel).where(
                DepartmentModel.id == department_id
            )
        )