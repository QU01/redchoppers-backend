import graphene
from quotations.schema import Query as QuotationsQuery, Mutation as QuotationsMutation


class Query(QuotationsQuery, graphene.ObjectType):
    pass


class Mutation(QuotationsMutation, graphene.ObjectType):
    pass


schema = graphene.Schema(query=Query, mutation=Mutation)