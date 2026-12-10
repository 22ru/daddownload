from bs4 import BeautifulSoup
import os
import re
import glob

def main():

    originalFile = open("413478.html", "r")

    oldSoup = BeautifulSoup(originalFile, "html.parser")

    html = '<head><link rel="stylesheet" href="../../../bs4.css"><link rel="stylesheet" href="../../../style.css"></head><body></body>'
    #html = '<head><link rel="stylesheet" href="style.css"></head><body></body>'

    newSoup = BeautifulSoup(html, "html.parser")

    user = oldSoup.find("div", class_="col-lg-2")
    user.find("div", class_="avatarWithName").decompose()
    user.find("a", attrs={"href": "/submissions"}).decompose()
    user.find("br").decompose()

    content = oldSoup.find("div", class_="col-lg-10")
    content.find("div", class_="row").decompose()
    content.find_all("div", "card")[1].decompose()

    newSoup.append(user)
    newSoup.append(content)

    newSoup.find("script").decompose();
    for a in newSoup.find_all("a"):
        a.unwrap()

    cleanedFile = open("cleaned.html", "wb")
    cleanedFile.write(newSoup.prettify("utf-8"))
    cleanedFile.close()

if __name__ == "__main__":
    main()

