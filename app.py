from flask import Flask, request
from flask_restful import Resource, Api
import re

app = Flask(__name__)
api = Api(app)

contacts = {}  
counter = 1    

def is_valid_phone(phone):
    return phone.isdigit() and len(phone) == 10

def is_valid_email(email):
    return re.match(r"[^@]+@[^@]+\.[^@]+", email)

class ContactListResource(Resource):
    def get(self):
        """Get all contacts"""
        return {"contacts": list(contacts.values())}, 200

    def post(self):
        """Create new contact"""
        global counter
        data = request.get_json()

        if not data.get("name"):
            return {"error": "Name is required"}, 400
        if not data.get("phone") or not is_valid_phone(data["phone"]):
            return {"error": "Phone must be 10 digits"}, 400
        if data.get("email") and not is_valid_email(data["email"]):
            return {"error": "Invalid email format"}, 400

        contact = {
            "id": counter,
            "name": data["name"],
            "phone": data["phone"],
            "email": data.get("email", "")
        }
        contacts[counter] = contact
        counter += 1

        return {"message": "Contact created", "contact": contact}, 201


class ContactResource(Resource):
    def get(self, contact_id):
        """Get a contact by ID"""
        contact = contacts.get(contact_id)
        if not contact:
            return {"error": "Contact not found"}, 404
        return contact, 200

    def put(self, contact_id):
        """Update a contact"""
        contact = contacts.get(contact_id)
        if not contact:
            return {"error": "Contact not found"}, 404

        data = request.get_json()

        if "name" in data and not data["name"]:
            return {"error": "Name cannot be empty"}, 400
        if "phone" in data and not is_valid_phone(data["phone"]):
            return {"error": "Phone must be 10 digits"}, 400
        if "email" in data and data["email"] and not is_valid_email(data["email"]):
            return {"error": "Invalid email format"}, 400

        contact.update({
            "name": data.get("name", contact["name"]),
            "phone": data.get("phone", contact["phone"]),
            "email": data.get("email", contact["email"])
        })

        return {"message": "Contact updated", "contact": contact}, 200

    def delete(self, contact_id):
        """Delete a contact"""
        if contact_id not in contacts:
            return {"error": "Contact not found"}, 404
        del contacts[contact_id]
        return {"message": "Contact deleted"}, 200

api.add_resource(ContactListResource, "/contacts")
api.add_resource(ContactResource, "/contacts/<int:contact_id>")


if __name__ == "__main__":
    app.run(debug=True)
