from bs4 import BeautifulSoup
import os
import re
import glob

def main():
    username = "ulala9"
    path = "archive/" + username + "/files/"
    imgPath = "archive/" + username + "/img/"
    indexFile = open("archive/" + username + "/index.html", "wb")


    html = '<head><link rel="stylesheet" href="../../style.css"></head><body></body>'

    indexSoup = BeautifulSoup(html, "html.parser")

    title = indexSoup.new_tag("h1")
    title.string = username
    indexSoup.body.append(title)

    container = indexSoup.new_tag("div", attrs={"class":"subContainer"})
    indexSoup.body.append(container)

    for file in sorted(glob.glob(path+'[0-9]*.html'), reverse=True):
        subNumber = file[file.rfind('/')+1:-5]
        subLink = indexSoup.new_tag("a", attrs={"class":"subLink"})

        subLink["href"] = "files/" + subNumber + ".html"

        subImg = indexSoup.new_tag("img", attrs={"loading":"lazy", "class":"subThumb"})

        imgLink = glob.glob(imgPath+subNumber+"*")
        if imgLink:
            imgLink = "img/" + imgLink[0][imgLink[0].rfind('/')+1:]
        else: 
            imgLink = glob.glob(imgPath+"explicit/"+subNumber+"*")
            if imgLink:
                imgLink = "img/explicit/" + imgLink[0][imgLink[0].rfind('/')+1:]
                subImg["class"] = subImg["class"] + ['explicit']
            else:
                print("Error: image not found!")
        subImg["src"] = imgLink
        subLink.append(subImg)
        container.append(subLink)

    indexFile.write(indexSoup.prettify("utf-8"))
    indexFile.close()

if __name__ == "__main__":
    main()

