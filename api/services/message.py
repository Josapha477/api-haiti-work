from api.models.messages import Message


def mark_contract_message_as_read(user, contract_id):
    return Message.objects.filter(
        recipient=user,
        contract_id=contract_id,
        status=Message.Status.UNREAD
    ).update(
        status=Message.Status.READ
    )